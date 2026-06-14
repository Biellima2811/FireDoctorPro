import subprocess
import os
import tkinter as tk
from tkinter import messagebox, filedialog, scrolledtext, simpledialog
from datetime import datetime
import socket

class ManutencaoBancoFirebird:
    
    @staticmethod
    def criar_pasta_logs():
        pasta_logs = r"C:\FireDoctor\Logs"
        if not os.path.exists(pasta_logs):
            try:
                os.makedirs(pasta_logs)
                print(f'Pasta de logs criada em: {pasta_logs}')
            except Exception as e:
                messagebox.showerror("Erro", f"Erro ao criar a pasta de logs: {e}")
                return None
        return pasta_logs

    @staticmethod
    def salvar_log(texto_terminal, nome_operacao):
        pasta_logs = ManutencaoBancoFirebird.criar_pasta_logs()
        if not pasta_logs:
            return
        
        data_hora = datetime.now().strftime("%Y%m%d_%H%M%S")
        nome_arquivo = f"{nome_operacao}_{data_hora}.txt"
        caminho_log = os.path.join(pasta_logs, nome_arquivo)
        
        try:
            with open(caminho_log, "w", encoding="utf-8") as arquivo_log:
                arquivo_log.write(texto_terminal.get("1.0", tk.END))
            
            texto_terminal.insert(tk.END, f"\nLog salvo em: {caminho_log}\n")
            texto_terminal.yview(tk.END)
        except Exception as e:
            messagebox.showerror("Erro", f"Erro ao salvar o log: {e}")
    
    @staticmethod
    def acessar_diretorio_firebird():
        caminho_padrao = r'C:\Fortes\Firebird_2_5\bin'
        try:
            if os.path.exists(caminho_padrao):
                print('Diretório do Firebird acessado com sucesso.')
                os.environ["PATH"] += os.pathsep + caminho_padrao
                return caminho_padrao
            else:
                inserir_caminho = filedialog.askdirectory(title="Selecione a pasta BIN do Firebird")
                if os.path.exists(inserir_caminho):
                    print('Diretório do Firebird acessado com sucesso.')
                    os.environ["PATH"] += os.pathsep + inserir_caminho
                    return inserir_caminho
                else:
                    messagebox.showerror("Erro", f"O diretório {inserir_caminho} não foi encontrado.")
                    return None
        except Exception as e:
            messagebox.showerror("Erro", f"Erro ao acessar o diretório do Firebird: {e}")
            return None
    
    @staticmethod
    def obter_caminho_banco():
        caminho_bd_padrao = r'C:\Fortes\AC\AC.FDB'
        if not os.path.exists(caminho_bd_padrao):
            messagebox.showwarning("Aviso", f"O arquivo {caminho_bd_padrao} não foi encontrado.")
            caminho_bd_padrao = filedialog.askopenfilename(title="Selecione o arquivo do banco de dados", filetypes=[("Firebird Database", "*.fdb")])
            if not os.path.exists(caminho_bd_padrao):
                messagebox.showerror("Erro", f"O arquivo {caminho_bd_padrao} não foi encontrado.")
                return None
        return caminho_bd_padrao
    
    @staticmethod
    def exibir_gstat_h(caminho_bd, texto_terminal):
        if not caminho_bd:
            return
        
        try:
            comando = ['gstat', '-h', caminho_bd]
            resultado = subprocess.run(comando, shell=False, check=True, text=True, capture_output=True)
            texto_terminal.insert(tk.END, f"Informações do banco de dados:\n{resultado.stdout}\n")
            texto_terminal.yview(tk.END)
        except subprocess.CalledProcessError as e:
            texto_terminal.insert(tk.END, f"Erro ao executar gstat -h:\n{e.stderr}\n")
            texto_terminal.yview(tk.END)
    
    @staticmethod
    def verificar_erros_banco(caminho_bd, texto_terminal):
        if not caminho_bd:
            return
        
        ManutencaoBancoFirebird.exibir_gstat_h(caminho_bd, texto_terminal)
        
        try:
            comando = ['gfix', '-v', '-f', caminho_bd, '-user', 'sysdba', '-pass', 'masterkey']
            resultado = subprocess.run(comando, shell=False, check=True, text=True, capture_output=True)
            texto_terminal.insert(tk.END, f'Verificação de erros no banco foi processada com sucesso. \n{resultado.stdout}\n')
            texto_terminal.yview(tk.END)
        except subprocess.CalledProcessError as e:
            texto_terminal.insert(tk.END, f'Erro ao verificar erros no banco de dados:\n{e.stderr}\n')
            texto_terminal.yview(tk.END)
        
        ManutencaoBancoFirebird.salvar_log(texto_terminal, "verificar_erros")
    
    @staticmethod
    def corrigir_erros_banco(caminho_bd, texto_terminal):
        if not caminho_bd:
            return
        
        ManutencaoBancoFirebird.exibir_gstat_h(caminho_bd, texto_terminal)
        
        try:
            comando = ['gfix', '-m', '-f', caminho_bd, '-user', 'sysdba', '-pass', 'masterkey']
            resultado = subprocess.run(comando, shell=False, check=True, text=True, capture_output=True)
            texto_terminal.insert(tk.END, f'Correção de erros no banco de dados foi processada com sucesso! \n{resultado.stdout}\n')
            texto_terminal.yview(tk.END)
        except subprocess.CalledProcessError as e:
            texto_terminal.insert(tk.END, f'Erro ao corrigir erros no banco de dados:\n{e.stderr}\n')
            texto_terminal.yview(tk.END)
        
        ManutencaoBancoFirebird.salvar_log(texto_terminal, "corrigir_erros")
            
    @staticmethod
    def Sweep_do_Banco(caminho_bd, texto_terminal):
        if not caminho_bd:
            return
        
        ManutencaoBancoFirebird.exibir_gstat_h(caminho_bd, texto_terminal)
        
        try:
            comando = ['gfix', '-sweep', '-user', 'sysdba', '-pass', 'masterkey', caminho_bd]
            resultado = subprocess.run(comando, shell=False, check=True, text=True, capture_output=True)
            texto_terminal.insert(tk.END, 'Sweep no banco de dados realizado com sucesso!...\n' + resultado.stdout + '\n')
            texto_terminal.yview(tk.END)
        except subprocess.CalledProcessError as e:
            texto_terminal.insert(tk.END, f'Erro ao limpar a lixeira do banco de dados:\n{e.stderr}\n')
            texto_terminal.yview(tk.END)
        
        ManutencaoBancoFirebird.salvar_log(texto_terminal, "sweep")
        
    @staticmethod
    def criar_pasta_se_nao_existir(caminho_pasta):
        if not os.path.exists(caminho_pasta):
            try:
                os.makedirs(caminho_pasta)
                print(f'Pasta {caminho_pasta} criada com sucesso.')
            except Exception as e:
                messagebox.showerror("Erro", f'Erro ao criar a pasta {caminho_pasta}:\n{e}')
                return False
        return True
    
    @staticmethod
    def Realizar_Backup_Banco(caminho_bd, texto_terminal, caminho_backup):
        if not caminho_bd:
            return
        
        try:
            comando = ['gbak', '-b', '-v', '-g', '-l', '-user', 'sysdba', '-pass', 'masterkey', caminho_bd, caminho_backup]
            processo = subprocess.Popen(comando, shell=False, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
            
            while True:
                output = processo.stdout.readline()
                if output == '' and processo.poll() is not None:
                    break
                if output:
                    texto_terminal.insert(tk.END, output)
                    texto_terminal.yview(tk.END)
                    texto_terminal.update()
            
            processo.wait()
            if processo.returncode == 0:
                texto_terminal.insert(tk.END, "\nBackup concluído com sucesso!\n")
            else:
                texto_terminal.insert(tk.END, f"\nErro ao fazer backup do banco de dados:\n{processo.stderr.read()}\n")
        except Exception as e:
            texto_terminal.insert(tk.END, f"\nErro inesperado: {e}\n")
        
        ManutencaoBancoFirebird.salvar_log(texto_terminal, "backup")
            
    @staticmethod
    def Realizar_Restore_Banco(texto_terminal, caminho_backup, caminho_restore):
        if not caminho_backup:
            return
        
        caminho_pasta_restore = os.path.dirname(caminho_restore)
        if not ManutencaoBancoFirebird.criar_pasta_se_nao_existir(caminho_pasta_restore):
            return
        
        try:
            comando = ['gbak', '-r', '-v', '-p', '8192', '-user', 'sysdba', '-pass', 'masterkey', '-REP', caminho_backup, caminho_restore]
            processo = subprocess.Popen(comando, shell=False, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
            
            while True:
                output = processo.stdout.readline()
                if output == '' and processo.poll() is not None:
                    break
                if output:
                    texto_terminal.insert(tk.END, output)
                    texto_terminal.yview(tk.END)
                    texto_terminal.update()
            
            processo.wait()
            if processo.returncode == 0:
                texto_terminal.insert(tk.END, "\nRestauração concluída com sucesso!\n")
            else:
                texto_terminal.insert(tk.END, f"\nErro ao restaurar o backup do banco de dados:\n{processo.stderr.read()}\n")
        except Exception as e:
            texto_terminal.insert(tk.END, f"\nErro inesperado: {e}\n")
        
        ManutencaoBancoFirebird.salvar_log(texto_terminal, "restore")
    
    @staticmethod
    def Executar_Todas_Etapas(texto_terminal):
        ManutencaoBancoFirebird.acessar_diretorio_firebird()
        caminho_bd = ManutencaoBancoFirebird.obter_caminho_banco()
        if caminho_bd:
            ManutencaoBancoFirebird.verificar_erros_banco(caminho_bd, texto_terminal)
            ManutencaoBancoFirebird.corrigir_erros_banco(caminho_bd, texto_terminal)
            ManutencaoBancoFirebird.Sweep_do_Banco(caminho_bd, texto_terminal)
            ManutencaoBancoFirebird.Realizar_Backup_Banco(caminho_bd, texto_terminal)
            ManutencaoBancoFirebird.Realizar_Restore_Banco(texto_terminal)
        messagebox.showinfo("Concluído", "Processo de manutenção completa do banco de dados foi concluído com sucesso.")
        
        ManutencaoBancoFirebird.salvar_log(texto_terminal, "manutencao_completa")

    @staticmethod
    def ManutencaoAutomatica(texto_terminal):
        ManutencaoBancoFirebird.acessar_diretorio_firebird()
        caminho_bd = ManutencaoBancoFirebird.obter_caminho_banco()
        if not caminho_bd:
            return
        
        diretorio_salvamento = filedialog.askdirectory(title="Selecione o diretório para salvar o backup e o restore")
        if not diretorio_salvamento:
            return
        
        caminho_backup = os.path.join(diretorio_salvamento, "backup_automatico.fbk")
        caminho_restore = os.path.join(diretorio_salvamento, "restore_automatico.fdb")
        
        ManutencaoBancoFirebird.verificar_erros_banco(caminho_bd, texto_terminal)
        ManutencaoBancoFirebird.corrigir_erros_banco(caminho_bd, texto_terminal)
        ManutencaoBancoFirebird.Sweep_do_Banco(caminho_bd, texto_terminal)
        ManutencaoBancoFirebird.Realizar_Backup_Banco(caminho_bd, texto_terminal, caminho_backup)
        ManutencaoBancoFirebird.Realizar_Restore_Banco(texto_terminal, caminho_backup, caminho_restore)
        
        messagebox.showinfo("Concluído", "Processo de manutenção automática concluído com sucesso!")
        
        ManutencaoBancoFirebird.salvar_log(texto_terminal, "manutencao_automatica")

class LoginScreen:
    def __init__(self, root):
        self.root = root
        self.root.title("Login - FireDoctor PRO")
        self.root.geometry("300x200")

        tk.Label(root, text="Usuário:").pack(pady=5)
        self.entry_usuario = tk.Entry(root)
        self.entry_usuario.pack(pady=5)

        tk.Label(root, text="Senha:").pack(pady=5)
        self.entry_senha = tk.Entry(root, show="*")
        self.entry_senha.pack(pady=5)

        tk.Button(root, text="Login", command=self.verificar_login).pack(pady=10)

    def verificar_login(self):
        usuario = self.entry_usuario.get()
        senha = self.entry_senha.get()
        
        if usuario == "SYSDBA" and senha == "MASTERKEY":
            self.root.destroy()
            abrir_aplicacao_principal()
        else:
            messagebox.showerror("Erro", "Usuário ou senha incorretos!")

class Aplicacao:
    def __init__(self, root):
        self.root = root
        self.root.title("FireDoctor PRO - 2.1.2 - GL Systems")
        self.root.geometry("600x600")

        main_frame = tk.Frame(root)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        self.status_frame = tk.Frame(main_frame)
        self.status_frame.pack(side=tk.RIGHT, fill=tk.Y, padx=8, pady=10)

        self.ip_label = tk.Label(self.status_frame, text=f"IP da Máquina: {self.obter_ip()}", font=("Arial", 10))
        self.ip_label.pack(pady=5)

        self.porta_labels = {}
        portas = [3050, 3051, 3052, 53052]
        for porta in portas:
            label = tk.Label(self.status_frame, text=f"Porta {porta}: Inativa", font=("Arial", 10))
            label.pack(pady=2)
            self.porta_labels[porta] = label

        self.atualizar_status_portas()

        button_frame = tk.Frame(main_frame)
        button_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=10, pady=8)

        self.texto_terminal = scrolledtext.ScrolledText(root, wrap=tk.WORD, width=80, height=10)
        self.texto_terminal.pack(padx=10, pady=10, fill=tk.BOTH, expand=True)

        desenvolvedor = tk.Label(root, text="Desenvolvido por Gabriel Levi - IT Systems and Solutions", font=("Arial", 8))
        desenvolvedor.pack(side=tk.BOTTOM, pady=10)

        botoes = [
            ("1. Verificar erros no banco de dados", self.verificar_erros),
            ("2. Corrigir erros no banco de dados", self.corrigir_erros),
            ("3. Limpar lixeira do banco de dados", self.limpar_lixeira),
            ("4. Fazer backup do banco de dados", self.fazer_backup),
            ("5. Restaurar backup do banco de dados", self.restaurar_backup),
            ("6. Manutenção completa", self.manutencao_completa),
            ("7. Manutenção Automática", self.manutencao_automatica),
            ("8. Sair", root.quit)
        ]

        for texto, comando in botoes:
            botao = tk.Button(button_frame, text=texto, command=comando, width=40)
            botao.pack(pady=5)

    def verificar_erros(self):
        caminho_bd = ManutencaoBancoFirebird.obter_caminho_banco()
        if caminho_bd:
            ManutencaoBancoFirebird.verificar_erros_banco(caminho_bd, self.texto_terminal)

    def corrigir_erros(self):
        caminho_bd = ManutencaoBancoFirebird.obter_caminho_banco()
        if caminho_bd:
            ManutencaoBancoFirebird.corrigir_erros_banco(caminho_bd, self.texto_terminal)

    def limpar_lixeira(self):
        caminho_bd = ManutencaoBancoFirebird.obter_caminho_banco()
        if caminho_bd:
            ManutencaoBancoFirebird.Sweep_do_Banco(caminho_bd, self.texto_terminal)

    def fazer_backup(self):
        caminho_bd = ManutencaoBancoFirebird.obter_caminho_banco()
        if caminho_bd:
            caminho_backup = filedialog.askdirectory(title="Selecione o diretório para salvar o backup")
            if caminho_backup:
                caminho_backup = os.path.join(caminho_backup, "backup.fbk")
                ManutencaoBancoFirebird.Realizar_Backup_Banco(caminho_bd, self.texto_terminal, caminho_backup)

    def restaurar_backup(self):
        caminho_backup = filedialog.askopenfilename(title="Selecione o arquivo de backup", filetypes=[("Firebird Backup", "*.fbk")])
        if caminho_backup:
            caminho_restore = filedialog.askdirectory(title="Selecione o diretório para restaurar o banco")
            if caminho_restore:
                caminho_restore = os.path.join(caminho_restore, "restore.fdb")
                ManutencaoBancoFirebird.Realizar_Restore_Banco(self.texto_terminal, caminho_backup, caminho_restore)

    def manutencao_completa(self):
        ManutencaoBancoFirebird.Executar_Todas_Etapas(self.texto_terminal)

    def manutencao_automatica(self):
        ManutencaoBancoFirebird.ManutencaoAutomatica(self.texto_terminal)

    def obter_ip(self):
        try:
            hostname = socket.gethostname()
            ip = socket.gethostbyname(hostname)
            return ip
        except Exception as e:
            return "Desconhecido"

    def verificar_porta(self, porta):
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(1)
            resultado = sock.connect_ex(('127.0.0.1', porta))
            sock.close()
            return resultado == 0
        except Exception as e:
            return False

    def atualizar_status_portas(self):
        portas = [3050, 3051, 3052, 53052]
        for porta in portas:
            if self.verificar_porta(porta):
                self.porta_labels[porta].config(text=f"Porta {porta}: Ativa", fg="green")
            else:
                self.porta_labels[porta].config(text=f"Porta {porta}: Inativa", fg="red")

def abrir_aplicacao_principal():
    root = tk.Tk()
    app = Aplicacao(root)
    root.mainloop()

if __name__ == "__main__":
    root = tk.Tk()
    login = LoginScreen(root)
    root.mainloop()