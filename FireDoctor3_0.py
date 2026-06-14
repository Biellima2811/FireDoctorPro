import os
import sys
import fdb
import ctypes
import logging
import socket
import configparser
import subprocess
from datetime import datetime
import tkinter as tk
from tkinter import ttk, messagebox, filedialog, scrolledtext

# Configuração básica de logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('firedoctor.log'),
        logging.StreamHandler()
    ]
)

class DatabaseManager:
    @staticmethod
    def get_base_path():
        """Retorna o caminho base do aplicativo"""
        if getattr(sys, 'frozen', False):
            return sys._MEIPASS
        return os.path.dirname(os.path.abspath(__file__))

    @staticmethod
    def get_firebird_tools_path():
        """Localiza os executáveis do Firebird"""
        base_path = DatabaseManager.get_base_path()
        possible_paths = [
            r'C:\Fortes\Firebird_2_5\bin',
            os.path.join(base_path, 'firebird_tools'),
            os.path.join(base_path, 'bin')
        ]
        
        for path in possible_paths:
            if os.path.exists(os.path.join(path, 'gbak.exe')):
                os.environ['PATH'] = f"{path};{os.environ['PATH']}"
                return path
        
        messagebox.showinfo("Localização Necessária", "Selecione a pasta BIN do Firebird")
        selected_path = filedialog.askdirectory(title="Selecione a pasta BIN do Firebird")
        if selected_path and os.path.exists(os.path.join(selected_path, 'gbak.exe')):
            os.environ['PATH'] = f"{selected_path};{os.environ['PATH']}"
            return selected_path
        
        messagebox.showerror("Erro Crítico", "Firebird não encontrado!")
        sys.exit(1)

    @staticmethod
    def get_database_path(default_path=r'C:\Fortes\AC\AC.FDB'):
        """Obtém o caminho do banco de dados"""
        if os.path.exists(default_path):
            return default_path
        
        messagebox.showwarning("Aviso", "Banco padrão não encontrado!")
        new_path = filedialog.askopenfilename(
            title="Selecione o arquivo do banco de dados",
            filetypes=[("Firebird Database", "*.fdb")]
        )
        return new_path if os.path.exists(new_path) else None

    @staticmethod
    def execute_command(command, success_message, error_message, log_name, text_widget):
        """Executa comandos externos com tratamento de erros"""
        try:
            result = subprocess.run(
                command,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                check=True,
                encoding='utf-8'
            )
            
            output = f"{success_message}\n{result.stdout}\n"
            text_widget.insert(tk.END, output)
            text_widget.see(tk.END)
            
            DatabaseManager.save_log(text_widget, log_name)
            return True
            
        except subprocess.CalledProcessError as e:
            error_output = f"{error_message}\nErro: {e.stderr}\n"
            text_widget.insert(tk.END, error_output)
            text_widget.see(tk.END)
            return False

    @staticmethod
    def save_log(text_widget, operation_name):
        """Salva logs das operações"""
        log_dir = os.path.join(DatabaseManager.get_base_path(), "Logs")
        os.makedirs(log_dir, exist_ok=True)
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        log_file = os.path.join(log_dir, f"{operation_name}_{timestamp}.log")
        
        try:
            with open(log_file, 'w', encoding='utf-8') as f:
                f.write(text_widget.get("1.0", tk.END))
            text_widget.insert(tk.END, f"\nLog salvo em: {log_file}\n")
        except Exception as e:
            messagebox.showerror("Erro ao salvar log", str(e))

class MainApp:
    def __init__(self, root):
        self.root = root
        self.setup_ui()
        self.setup_menu()
        self.check_dependencies()
        
        # Configuração inicial
        self.database_path = None
        self.isql_path = None
        self.current_log = None

    def setup_ui(self):
        """Configura a interface gráfica principal"""
        self.root.title("FireDoctor PRO 3.0 - GL Systems")
        self.root.geometry("1024x768")
        
        # Configuração de tema
        self.style = ttk.Style()
        self.style.theme_use('clam')
        
        # Frame principal
        main_frame = ttk.Frame(self.root)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Área de texto para logs
        self.log_text = scrolledtext.ScrolledText(
            main_frame,
            wrap=tk.WORD,
            font=('Consolas', 10)
        )
        self.log_text.pack(fill=tk.BOTH, expand=True)
        
        # Barra de status
        self.status_bar = ttk.Frame(self.root)
        self.status_bar.pack(fill=tk.X, side=tk.BOTTOM)
        
        ttk.Label(self.status_bar, text=f"IP: {self.get_local_ip()}").pack(side=tk.LEFT, padx=10)
        ttk.Label(self.status_bar, text="Firebird 2.5").pack(side=tk.RIGHT, padx=10)
        ttk.Label(self.status_bar, text="GL Systems © 2024").pack(side=tk.RIGHT, padx=10)
        
        # Botões de ação
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(fill=tk.X, pady=10)
        
        actions = [
            ("Verificar Erros", self.check_errors),
            ("Corrigir Erros", self.fix_errors),
            ("Executar Sweep", self.run_sweep),
            ("Backup", self.backup),
            ("Restore", self.restore),
            ("Manutenção Completa", self.full_maintenance),
        ]
        
        for text, command in actions:
            btn = ttk.Button(button_frame, text=text, command=command)
            btn.pack(side=tk.LEFT, padx=5)

    def setup_menu(self):
        """Configura o menu superior"""
        menubar = tk.Menu(self.root)
        
        # Menu Arquivo
        file_menu = tk.Menu(menubar, tearoff=0)
        file_menu.add_command(label="Sair", command=self.root.quit)
        menubar.add_cascade(label="Arquivo", menu=file_menu)
        
        # Menu Ferramentas
        tools_menu = tk.Menu(menubar, tearoff=0)
        tools_menu.add_command(label="Testar Conexões", command=self.open_network_tools)
        tools_menu.add_command(label="Verificar Disco", command=self.open_disk_tools)
        tools_menu.add_command(label="Comparador de Bancos", command=self.open_db_comparator)
        menubar.add_cascade(label="Ferramentas", menu=tools_menu)
        
        self.root.config(menu=menubar)

    def check_dependencies(self):
        """Verifica dependências necessárias"""
        try:
            DatabaseManager.get_firebird_tools_path()
            if 'fdb' not in sys.modules:
                messagebox.showerror("Erro", "Driver FDB não encontrado!")
                sys.exit(1)
        except Exception as e:
            logging.error(f"Erro nas dependências: {e}")
            sys.exit(1)

    def get_local_ip(self):
        """Obtém o IP local da máquina"""
        try:
            return socket.gethostbyname(socket.gethostname())
        except:
            return "127.0.0.1"

    # Métodos de operações principais
    def check_errors(self):
        self.database_path = DatabaseManager.get_database_path()
        if self.database_path:
            command = [
                'gfix', '-v', '-f',
                self.database_path,
                '-user', 'sysdba',
                '-pass', 'masterkey'
            ]
            DatabaseManager.execute_command(
                command,
                "Verificação de erros concluída!",
                "Falha na verificação de erros!",
                "check_errors",
                self.log_text
            )

    def fix_errors(self):
        if self.database_path:
            command = [
                'gfix', '-m', '-f',
                self.database_path,
                '-user', 'sysdba',
                '-pass', 'masterkey'
            ]
            DatabaseManager.execute_command(
                command,
                "Correção de erros concluída!",
                "Falha na correção de erros!",
                "fix_errors",
                self.log_text
            )

    def run_sweep(self):
        if self.database_path:
            command = [
                'gfix', '-sweep',
                '-user', 'sysdba',
                '-pass', 'masterkey',
                self.database_path
            ]
            DatabaseManager.execute_command(
                command,
                "Sweep executado com sucesso!",
                "Falha ao executar sweep!",
                "sweep",
                self.log_text
            )

    def backup(self):
        self.database_path = DatabaseManager.get_database_path()
        if self.database_path:
            save_path = filedialog.asksaveasfilename(
                defaultextension=".fbk",
                filetypes=[("Firebird Backup", "*.fbk")]
            )
            if save_path:
                command = [
                    'gbak', '-b', '-v', '-g', '-l',
                    '-user', 'sysdba',
                    '-pass', 'masterkey',
                    self.database_path,
                    save_path
                ]
                DatabaseManager.execute_command(
                    command,
                    "Backup concluído com sucesso!",
                    "Falha no backup!",
                    "backup",
                    self.log_text
                )

    def restore(self):
        backup_file = filedialog.askopenfilename(
            filetypes=[("Firebird Backup", "*.fbk")]
        )
        if backup_file:
            restore_path = filedialog.asksaveasfilename(
                defaultextension=".fdb",
                filetypes=[("Firebird Database", "*.fdb")]
            )
            if restore_path:
                command = [
                    'gbak', '-r', '-v', '-p', '8192',
                    '-user', 'sysdba',
                    '-pass', 'masterkey', '-REP',
                    backup_file,
                    restore_path
                ]
                DatabaseManager.execute_command(
                    command,
                    "Restauração concluída!",
                    "Falha na restauração!",
                    "restore",
                    self.log_text
                )

    def full_maintenance(self):
        self.check_errors()
        self.fix_errors()
        self.run_sweep()
        self.backup()
        messagebox.showinfo("Concluído", "Manutenção completa finalizada!")

    # Métodos para ferramentas auxiliares
    def open_network_tools(self):
        NetworkToolsWindow(self.root)

    def open_disk_tools(self):
        DiskToolsWindow(self.root)

    def open_db_comparator(self):
        DBComparatorWindow(self.root)

class NetworkToolsWindow(tk.Toplevel):
    def __init__(self, parent):
        super().__init__(parent)
        self.title("Ferramentas de Rede")
        self.geometry("600x400")
        self.setup_ui()

    def setup_ui(self):
        main_frame = ttk.Frame(self)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # Controles de teste de conexão
        conn_frame = ttk.LabelFrame(main_frame, text="Teste de Conexão")
        conn_frame.pack(fill=tk.X, pady=5)

        ttk.Label(conn_frame, text="Endereço:").grid(row=0, column=0, padx=5)
        self.ip_entry = ttk.Entry(conn_frame)
        self.ip_entry.grid(row=0, column=1, padx=5)

        ttk.Label(conn_frame, text="Porta:").grid(row=1, column=0, padx=5)
        self.port_entry = ttk.Entry(conn_frame)
        self.port_entry.grid(row=1, column=1, padx=5)

        ttk.Button(conn_frame, text="Testar Ping", command=self.test_ping).grid(row=2, column=0, pady=5)
        ttk.Button(conn_frame, text="Testar Porta", command=self.test_port).grid(row=2, column=1, pady=5)

        # Área de resultados
        self.result_text = scrolledtext.ScrolledText(
            main_frame,
            wrap=tk.WORD,
            height=10
        )
        self.result_text.pack(fill=tk.BOTH, expand=True)

    def test_ping(self):
        host = self.ip_entry.get()
        if host:
            try:
                result = subprocess.run(
                    ['ping', '-n', '4', host],
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                    text=True
                )
                self.result_text.insert(tk.END, result.stdout)
                self.result_text.see(tk.END)
            except Exception as e:
                messagebox.showerror("Erro", str(e))

    def test_port(self):
        host = self.ip_entry.get()
        port = self.port_entry.get()
        if host and port:
            try:
                with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
                    s.settimeout(2)
                    result = s.connect_ex((host, int(port)))
                    status = "ABERTA" if result == 0 else "FECHADA"
                    self.result_text.insert(tk.END, f"Porta {port}: {status}\n")
                    self.result_text.see(tk.END)
            except Exception as e:
                messagebox.showerror("Erro", str(e))

class LoginWindow(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Login - FireDoctor PRO")
        self.geometry("300x200")
        self.setup_ui()

    def setup_ui(self):
        main_frame = ttk.Frame(self)
        main_frame.pack(padx=20, pady=20)

        ttk.Label(main_frame, text="Usuário:").grid(row=0, column=0, pady=5)
        self.user_entry = ttk.Entry(main_frame)
        self.user_entry.grid(row=0, column=1, pady=5)

        ttk.Label(main_frame, text="Senha:").grid(row=1, column=0, pady=5)
        self.pass_entry = ttk.Entry(main_frame, show="*")
        self.pass_entry.grid(row=1, column=1, pady=5)

        ttk.Button(main_frame, text="Login", command=self.verify_credentials).grid(row=2, columnspan=2, pady=10)

        ttk.Label(main_frame, text="Desenvolvido por Gabriel Levi\nIT Systems and Solutions", 
                justify=tk.CENTER).grid(row=3, columnspan=2)

    def verify_credentials(self):
        user = self.user_entry.get()
        password = self.pass_entry.get()
        if user == "SYSDBA" and password == "MASTERKEY":
            self.destroy()
            MainApp(tk.Tk()).root.mainloop()
        else:
            messagebox.showerror("Erro", "Credenciais inválidas!")

if __name__ == "__main__":
    if os.name == 'nt':
        ctypes.windll.shcore.SetProcessDpiAwareness(1)
    
    login = LoginWindow()
    login.mainloop()