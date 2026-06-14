import subprocess
import os
import tkinter as tk
from tkinter import messagebox, filedialog, scrolledtext, simpledialog, ttk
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
    
    def acessar_diretorio_firebird():
        Caminhos = [
            r'C:\Fortes\Firebird_2_5\F\bin',
            r'C:\Fortes\Firebird\Firebird_2_5\bin',
            r'C:\Program Files (x86)\Firebird\Firebird_2_5\bin',
            r'C:\Program FilesFortes\Firebird_2_5\bin'
            ]
        try:
            for caminho_padrao in Caminhos:
                if os.path.exists(caminho_padrao):
                    print('Diretório do Firebird acessado com sucesso.')
                    os.environ["PATH"] += os.pathsep + caminho_padrao
                    return caminho_padrao
        
            # Caso nenhum caminho pré-definido funcione:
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
    def sweep_do_banco(caminho_bd, texto_terminal):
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
    def realizar_backup_banco(caminho_bd, texto_terminal, caminho_backup):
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
    def realizar_restore_banco(texto_terminal, caminho_backup, caminho_restore):
        if not caminho_backup:
            return
        
        caminho_pasta_restore = os.path.dirname(caminho_restore)
        if not ManutencaoBancoFirebird.criar_pasta_se_nao_existir(caminho_pasta_restore):
            return
        
        try:
            comando = ['gbak', '-r', '-v', '-p', '8192', '-user', 'sysdba', '-pass', 'masterkey', '-rep', caminho_backup, caminho_restore]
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
    def executar_todas_etapas(texto_terminal):
        ManutencaoBancoFirebird.acessar_diretorio_firebird()
        caminho_bd = ManutencaoBancoFirebird.obter_caminho_banco()
        if caminho_bd:
            diretorio_salvamento = filedialog.askdirectory(title="Selecione o diretório para salvar o backup e o restore")
            if not diretorio_salvamento:
                return
            caminho_backup = os.path.join(diretorio_salvamento, "backup_completo.fbk")
            caminho_restore = os.path.join(diretorio_salvamento, "restore_completo.fdb")
            
            ManutencaoBancoFirebird.verificar_erros_banco(caminho_bd, texto_terminal)
            ManutencaoBancoFirebird.corrigir_erros_banco(caminho_bd, texto_terminal)
            ManutencaoBancoFirebird.sweep_do_banco(caminho_bd, texto_terminal)
            ManutencaoBancoFirebird.realizar_backup_banco(caminho_bd, texto_terminal, caminho_backup)
            ManutencaoBancoFirebird.realizar_restore_banco(texto_terminal, caminho_backup, caminho_restore)
        messagebox.showinfo("Concluído", "Processo de manutenção completa do banco de dados foi concluído com sucesso.")
        
        ManutencaoBancoFirebird.salvar_log(texto_terminal, "manutencao_completa")

    @staticmethod
    def manutencao_automatica(texto_terminal):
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
        ManutencaoBancoFirebird.sweep_do_banco(caminho_bd, texto_terminal)
        ManutencaoBancoFirebird.realizar_backup_banco(caminho_bd, texto_terminal, caminho_backup)
        ManutencaoBancoFirebird.realizar_restore_banco(texto_terminal, caminho_backup, caminho_restore)
        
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
        desenvolvedor = tk.Label(root, text="Desenvolvido por Gabriel Levi - IT Systems and Solutions", font=("Arial", 8))
        desenvolvedor.pack(side=tk.BOTTOM, pady=10)

    def verificar_login(self):
        usuario = self.entry_usuario.get().upper()
        senha = self.entry_senha.get().upper()
        
        if usuario == "SYSDBA" and senha == "MASTERKEY":
            self.root.destroy()
            abrir_aplicacao_principal()
        else:
            messagebox.showerror("Erro", "Usuário ou senha incorretos!")

class Aplicacao:
    def __init__(self, root):
        self.root = root
        self.root.title("FireDoctor PRO - 3.0 - GL Systems and Solutions")
        self.root.geometry("800x700")

        self.notebook = ttk.Notebook(root)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        self.frame_manutencao = ttk.Frame(self.notebook)
        self.notebook.add(self.frame_manutencao, text="Manutenção")
        self.criar_aba_manutencao()

        self.frame_ferramentas = ttk.Frame(self.notebook)
        self.notebook.add(self.frame_ferramentas, text="Ferramentas")
        self.criar_aba_ferramentas()

        self.frame_comparar = ttk.Frame(self.notebook)
        self.notebook.add(self.frame_comparar, text="Comparar Bancos")
        self.criar_aba_comparar()

        self.criar_secao_status_terminal()
        self.verificar_portas()
       

    def criar_aba_manutencao(self):
        button_frame = tk.Frame(self.frame_manutencao)
        button_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=10, pady=8)

        botoes = [
            ("Verificar erros no banco", self.verificar_erros),
            ("Corrigir erros no banco", self.corrigir_erros),
            ("Limpar lixeira do banco", self.limpar_lixeira),
            ("Fazer backup do banco", self.fazer_backup),
            ("Restaurar backup do banco", self.restaurar_backup),
            ("Manutenção completa", self.manutencao_completa),
            ("Manutenção Automática", self.manutencao_automatica),
            ("Sair (2X)", self.root.quit)
        ]

        for texto, comando in botoes:
            botao = tk.Button(button_frame, text=texto, command=comando, width=30)
            botao.pack(pady=5)

    def criar_aba_ferramentas(self):
        frame = tk.Frame(self.frame_ferramentas)
        frame.pack(padx=10, pady=10, fill=tk.BOTH, expand=True)

        tk.Label(frame, text="Endereço IP:").grid(row=0, column=0, sticky="w")
        self.entrada_ip = tk.Entry(frame, width=20)
        self.entrada_ip.grid(row=0, column=1, padx=5, pady=5)

        tk.Label(frame, text="Porta:").grid(row=1, column=0, sticky="w")
        self.entrada_porta = tk.Entry(frame, width=20)
        self.entrada_porta.grid(row=1, column=1, padx=5, pady=5)

        tk.Button(frame, text="Testar Ping", command=self.teste_ping).grid(row=2, column=0, pady=5)
        tk.Button(frame, text="Testar Porta", command=self.teste_porta).grid(row=2, column=1, pady=5)

        tk.Label(frame, text="Informe o Disco (ex: D:):").grid(row=3, column=0, sticky="w")
        self.entrada_disco = tk.Entry(frame, width=20)
        self.entrada_disco.grid(row=3, column=1, padx=5, pady=5)

        self.var_f = tk.BooleanVar()
        self.var_r = tk.BooleanVar()
        self.var_x = tk.BooleanVar()

        tk.Checkbutton(frame, text="Corrigir erros", variable=self.var_f).grid(row=4, column=0, columnspan=2, sticky="w")
        tk.Checkbutton(frame, text="Setores defeituosos", variable=self.var_r).grid(row=5, column=0, columnspan=2, sticky="w")
        tk.Checkbutton(frame, text="Forçar desmontagem", variable=self.var_x).grid(row=6, column=0, columnspan=2, sticky="w")

        tk.Button(frame, text="Verificar Disco", command=self.verificar_disco).grid(row=7, column=0, columnspan=2, pady=10)

    def criar_aba_comparar(self):
        frame = tk.Frame(self.frame_comparar)
        frame.pack(pady=10, padx=10, fill=tk.BOTH, expand=True)

        tk.Label(frame, text="Banco de Dados 1:").pack()
        self.entry_db1 = tk.Entry(frame, width=50)
        self.entry_db1.pack()
        tk.Button(frame, text="Clique aqui para selecionar um banco", command=lambda: self.select_db(self.entry_db1)).pack()

        tk.Label(frame, text="Banco de Dados 2:").pack()
        self.entry_db2 = tk.Entry(frame, width=50)
        self.entry_db2.pack()
        tk.Button(frame, text="Clique aqui para selecionar outro banco", command=lambda: self.select_db(self.entry_db2)).pack()
        
        tk.Button(frame, text="Configurar isql.exe", command=self.select_isql_file).pack(pady=5)
        tk.Button(frame, text="Comparar base de dados", command=self.compare_databases).pack(pady=10)

        self.tree = ttk.Treeview(frame, columns=("Linha", "Banco 1", "Banco 2"), show="headings")
        self.tree.heading("Linha", text="Linha")
        self.tree.heading("Banco 1", text="Banco 1")
        self.tree.heading("Banco 2", text="Banco 2")
        self.tree.pack(fill=tk.BOTH, expand=True)

    def criar_secao_status_terminal(self):
        status_frame = tk.Frame(self.root)
        status_frame.pack(side=tk.BOTTOM, fill=tk.X, padx=10, pady=5)

        self.ip_label = tk.Label(status_frame, text=f"IP: {self.obter_ip()}", font=("Arial", 10))
        self.ip_label.pack(side=tk.LEFT, padx=5)

        self.porta_labels = {}
        portas = [3050, 3051, 3052, 53052]
        for porta in portas:
            label = tk.Label(status_frame, text=f"Porta {porta}: Inativa", font=("Arial", 10))
            label.pack(side=tk.LEFT, padx=5)
            self.porta_labels[porta] = label

        self.texto_terminal = scrolledtext.ScrolledText(self.root, wrap=tk.WORD, width=100, height=10)
        self.texto_terminal.pack(padx=10, pady=10, fill=tk.BOTH, expand=True)

        desenvolvedor = tk.Label(self.root, text="Desenvolvido por Gabriel Levi - IT Systems and Solutions", 
                               font=("Arial", 10))
        desenvolvedor.pack(side=tk.BOTTOM, pady=2)

    def obter_ip(self):
        try:
            hostname = socket.gethostname()
            ip = socket.gethostbyname(hostname)
            return ip
        except:
            return "Não disponível"

    def verificar_portas(self):
        for porta in self.porta_labels:
            try:
                sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                sock.settimeout(1)
                resultado = sock.connect_ex(('127.0.0.1', porta))
                if resultado == 0:
                    self.porta_labels[porta].config(text=f"Porta {porta}: Ativa", fg="green")
                else:
                    self.porta_labels[porta].config(text=f"Porta {porta}: Inativa", fg="red")
                sock.close()
            except Exception as e:
                self.porta_labels[porta].config(text=f"Porta {porta}: Erro", fg="orange")

    def executar_comando(self, comando):
        processo = subprocess.Popen(comando, stdout=subprocess.PIPE, stderr=subprocess.PIPE, shell=True)
        saida, erro = processo.communicate()
        return saida.decode('utf-8', errors='ignore'), erro.decode('utf-8', errors='ignore')

    def atualizar_saida(self, texto):
        self.texto_terminal.insert(tk.END, texto)
        self.texto_terminal.see(tk.END)
        self.texto_terminal.update()

    def teste_ping(self):
        host = self.entrada_ip.get()
        if not host:
            messagebox.showwarning("Aviso", "Insira um endereço IP para testar o ping.")
            return
        saida, erro = self.executar_comando(f"ping {host}")
        self.atualizar_saida(saida + erro)

    def teste_porta(self):
        host = self.entrada_ip.get()
        porta = self.entrada_porta.get()
        if not host or not porta:
            messagebox.showwarning("Aviso", "Insira IP e porta para testar.")
            return
        try:
            porta = int(porta)
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(2)
            resultado = sock.connect_ex((host, porta))
            if resultado == 0:
                self.atualizar_saida(f"Conexão com {host}:{porta} bem-sucedida.\n")
            else:
                self.atualizar_saida(f"Conexão com {host}:{porta} falhou.\n")
            sock.close()
        except Exception as e:
            self.atualizar_saida(f"Erro: {e}\n")

    def verificar_disco(self):
        disco = self.entrada_disco.get()
        if not disco:
            messagebox.showwarning("Aviso", "Insira uma unidade de disco.")
            return
        
        opcoes = []
        if self.var_f.get(): opcoes.append("/f")
        if self.var_r.get(): opcoes.append("/r")
        if self.var_x.get(): opcoes.append("/x")
        
        comando = f"chkdsk {disco} {' '.join(opcoes)}"
        
        try:
            processo = subprocess.Popen(
                comando,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                shell=True,
                text=True,
                encoding='utf-8',
                errors='ignore'
            )
            
            while True:
                output = processo.stdout.readline()
                if output == '' and processo.poll() is not None:
                    break
                if output:
                    self.atualizar_saida(output)
            
            self.atualizar_saida("\nVerificação de disco concluída.\n")
        except Exception as e:
            self.atualizar_saida(f"Erro: {e}\n")

    def select_db(self, entry_widget):
        file_path = filedialog.askopenfilename(filetypes=[("Firebird Databases", "*.fdb")])
        if file_path:
            entry_widget.delete(0, tk.END)
            entry_widget.insert(0, file_path)

    def select_isql_file(self):
        """Permite que o usuário selecione manualmente o arquivo isql.exe."""
        isql_path = filedialog.askopenfilename(
            title="Selecione o arquivo isql.exe",filetypes=[("Executável", "*.exe")])
        
        if os.path.exists(isql_path):
            print(f"Arquivo isql.exe selecionado: {isql_path}")
            self.isql_path = isql_path  # Salva o caminho selecionado no objeto
            messagebox.showinfo("Sucesso", "Arquivo isql.exe foi configurado com sucesso.")
        else:
            messagebox.showerror("Erro", "O arquivo isql.exe não foi selecionado ou não existe.")
            self.isql_path = None

    def extract_metadata(self, db_path, output_file):
        """Extrai os metadados usando o isql.exe."""
        try:
            # Verifica se o caminho do isql.exe foi previamente definido
            if not hasattr(self, 'isql_path') or not os.path.exists(self.isql_path):
                messagebox.showerror("Erro", "O arquivo isql.exe não está configurado. Por favor, configure-o primeiro.")
                return

            # Monta o comando para execução
            command = f'"{self.isql_path}" -u sysdba -p masterkey -x "{db_path}" > "{output_file}"'
            result = subprocess.run(command, shell=True, capture_output=True, text=True)

            # Processa os resultados
            if result.returncode == 0:
                messagebox.showinfo("Sucesso", "Metadados extraídos com sucesso!")
            else:
                messagebox.showerror("Erro", f"Falha ao extrair metadados:\n{result.stderr}")
        except Exception as e:
            messagebox.showerror("Erro", f"Ocorreu um erro ao executar o comando:\n{e}")

    def compare_files(self, file1, file2):
        with open(file1, 'r', encoding='latin-1') as f1, open(file2, 'r', encoding='latin-1') as f2:
            lines1 = f1.readlines()
            lines2 = f2.readlines()
        
        differences = []
        for i, (line1, line2) in enumerate(zip(lines1, lines2)):
            if line1.strip() != line2.strip():
                differences.append((i + 1, line1.strip(), line2.strip()))
        
        return differences

    def compare_databases(self):
        db1 = self.entry_db1.get()
        db2 = self.entry_db2.get()
        
        if not db1 or not db2:
            messagebox.showwarning("Aviso", "Selecione os dois bancos.")
            return
        
        metadata1 = "metadata_db1.sql"
        metadata2 = "metadata_db2.sql"
        
        self.extract_metadata(db1, metadata1)
        self.extract_metadata(db2, metadata2)
        
        if os.path.getsize(metadata1) == 0 or os.path.getsize(metadata2) == 0:
            messagebox.showerror("Erro", "Extração de metadados falhou.")
            return
        
        differences = self.compare_files(metadata1, metadata2)
        
        for row in self.tree.get_children():
            self.tree.delete(row)
        
        if differences:
            for diff in differences:
                self.tree.insert("", "end", values=(diff[0], diff[1], diff[2]))
            messagebox.showwarning("Diferenças", f"{len(differences)} diferenças encontradas.")
        else:
            messagebox.showinfo("Comparação", "Bancos são idênticos.")

    def verificar_erros(self):
        ManutencaoBancoFirebird.acessar_diretorio_firebird()
        caminho_bd = ManutencaoBancoFirebird.obter_caminho_banco()
        if caminho_bd:
            ManutencaoBancoFirebird.verificar_erros_banco(caminho_bd, self.texto_terminal)

    def corrigir_erros(self):
        ManutencaoBancoFirebird.acessar_diretorio_firebird()
        caminho_bd = ManutencaoBancoFirebird.obter_caminho_banco()
        if caminho_bd:
            ManutencaoBancoFirebird.corrigir_erros_banco(caminho_bd, self.texto_terminal)

    def limpar_lixeira(self):
        ManutencaoBancoFirebird.acessar_diretorio_firebird()
        caminho_bd = ManutencaoBancoFirebird.obter_caminho_banco()
        if caminho_bd:
            ManutencaoBancoFirebird.sweep_do_banco(caminho_bd, self.texto_terminal)

    def fazer_backup(self):
        ManutencaoBancoFirebird.acessar_diretorio_firebird()
        caminho_bd = ManutencaoBancoFirebird.obter_caminho_banco()
        if caminho_bd:
            diretorio_salvamento = filedialog.askdirectory(title="Selecione o diretório para salvar o backup")
            if diretorio_salvamento:
                caminho_backup = os.path.join(diretorio_salvamento, "backup.fbk")
                ManutencaoBancoFirebird.realizar_backup_banco(caminho_bd, self.texto_terminal, caminho_backup)

    def restaurar_backup(self):
        caminho_backup = filedialog.askopenfilename(title="Selecione o arquivo de backup", filetypes=[("Backup Files", "*.fbk")])
        if caminho_backup:
            diretorio_restore = filedialog.askdirectory(title="Selecione o diretório para restaurar")
            if diretorio_restore:
                caminho_restore = os.path.join(diretorio_restore, "restore.fdb")
                ManutencaoBancoFirebird.realizar_restore_banco(self.texto_terminal, caminho_backup, caminho_restore)

    def manutencao_completa(self):
        ManutencaoBancoFirebird.executar_todas_etapas(self.texto_terminal)

    def manutencao_automatica(self):
        ManutencaoBancoFirebird.manutencao_automatica(self.texto_terminal)

def abrir_aplicacao_principal():
    root = tk.Tk()
    app = Aplicacao(root)
    root.mainloop()

if __name__ == "__main__":
    root = tk.Tk()
    login = LoginScreen(root)
    root.mainloop()