import subprocess
import os
import tkinter as tk
from tkinter import messagebox, filedialog, scrolledtext, simpledialog

class ManutencaoBancoFirebird:
    
    @staticmethod
    def acessar_diretorio_firebird():
        caminho_padrao = r'C:\Fortes\Firebird_2_5\bin'
        try:
            if os.path.exists(caminho_padrao):
                print('Diretório do Firebird acessado com sucesso.')
                # Adiciona o diretório ao PATH temporariamente
                os.environ["PATH"] += os.pathsep + caminho_padrao
                return caminho_padrao
            else:
                inserir_caminho = filedialog.askdirectory(title="Selecione a pasta BIN do Firebird")
                if os.path.exists(inserir_caminho):
                    print('Diretório do Firebird acessado com sucesso.')
                    # Adiciona o diretório ao PATH temporariamente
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
            resultado = subprocess.run(comando, shell=True, check=True, text=True, capture_output=True)
            texto_terminal.insert(tk.END, f"Informações do banco de dados:\n{resultado.stdout}\n")
            texto_terminal.yview(tk.END)
        except subprocess.CalledProcessError as e:
            texto_terminal.insert(tk.END, f"Erro ao executar gstat -h:\n{e.stderr}\n")
            texto_terminal.yview(tk.END)
    
    @staticmethod
    def verificar_erros_banco(caminho_bd, texto_terminal):
        if not caminho_bd:
            return
        
        # Exibe informações do gstat -h antes de verificar erros
        ManutencaoBancoFirebird.exibir_gstat_h(caminho_bd, texto_terminal)
        
        # Comando para verificar erros no banco de dados
        try:
            comando = ['gfix', '-v', '-f', caminho_bd, '-user', 'sysdba', '-pass', 'masterkey']
            resultado = subprocess.run(comando, shell=True, check=True, text=True, capture_output=True)
            texto_terminal.insert(tk.END, f'Verificação de erros no banco foi processada com sucesso. \n{resultado.stdout}\n')
            texto_terminal.yview(tk.END)
        except subprocess.CalledProcessError as e:
            texto_terminal.insert(tk.END, f'Erro ao verificar erros no banco de dados:\n{e.stderr}\n')
            texto_terminal.yview(tk.END)
    
    @staticmethod
    def corrigir_erros_banco(caminho_bd, texto_terminal):
        if not caminho_bd:
            return
        
        # Exibe informações do gstat -h antes de corrigir erros
        ManutencaoBancoFirebird.exibir_gstat_h(caminho_bd, texto_terminal)
        
        # Comando para corrigir erros no banco de dados
        try:
            comando = ['gfix', '-m', '-f', caminho_bd, '-user', 'sysdba', '-pass', 'masterkey']
            resultado = subprocess.run(comando, shell=True, check=True, text=True, capture_output=True)
            texto_terminal.insert(tk.END, f'Correção de erros no banco de dados foi processada com sucesso! \n{resultado.stdout}\n')
            texto_terminal.yview(tk.END)
        except subprocess.CalledProcessError as e:
            texto_terminal.insert(tk.END, f'Erro ao corrigir erros no banco de dados:\n{e.stderr}\n')
            texto_terminal.yview(tk.END)
            
    @staticmethod
    def Sweep_do_Banco(caminho_bd, texto_terminal):
        if not caminho_bd:
            return
        
        # Exibe informações do gstat -h antes de realizar o sweep
        ManutencaoBancoFirebird.exibir_gstat_h(caminho_bd, texto_terminal)
        
        # Comando para realizar o sweep no banco de dados. 
        try:
            comando = ['gfix', '-sweep', '-user', 'sysdba', '-pass', 'masterkey', caminho_bd]
            resultado = subprocess.run(comando, shell=True, check=True, text=True, capture_output=True)
            texto_terminal.insert(tk.END, 'Sweep no banco de dados realizado com sucesso!...\n' + resultado.stdout + '\n')
            texto_terminal.yview(tk.END)
        except subprocess.CalledProcessError as e:
            texto_terminal.insert(tk.END, f'Erro ao limpar a lixeira do banco de dados:\n{e.stderr}\n')
            texto_terminal.yview(tk.END)
        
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
        
        # Comando para realizar o backup do banco de dados. 
        try:
            comando = ['gbak', '-b', '-v', '-g', '-l', '-user', 'sysdba', '-pass', 'masterkey', caminho_bd, caminho_backup]
            processo = subprocess.Popen(comando, shell=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
            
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
            
    @staticmethod
    def Realizar_Restore_Banco(texto_terminal, caminho_backup, caminho_restore):
        if not caminho_backup:
            return
        
        # Verifica e cria a pasta de restauração se não existir
        caminho_pasta_restore = os.path.dirname(caminho_restore)
        if not ManutencaoBancoFirebird.criar_pasta_se_nao_existir(caminho_pasta_restore):
            return
        
        # Comando para realizar restore do banco de dados.
        try:
            comando = ['gbak', '-r', '-v', '-p', '8192', '-user', 'sysdba', '-pass', 'masterkey', '-REP', caminho_backup, caminho_restore]
            processo = subprocess.Popen(comando, shell=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
            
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

    @staticmethod
    def ManutencaoAutomatica(texto_terminal):
        ManutencaoBancoFirebird.acessar_diretorio_firebird()
        # Solicita o caminho do banco de dados
        caminho_bd = ManutencaoBancoFirebird.obter_caminho_banco()
        if not caminho_bd:
            return
        
        # Solicita o diretório para salvar o backup e o restore
        diretorio_salvamento = filedialog.askdirectory(title="Selecione o diretório para salvar o backup e o restore")
        if not diretorio_salvamento:
            return
        
        # Define os caminhos para o backup e o restore
        caminho_backup = os.path.join(diretorio_salvamento, "backup_automatico.fbk")
        caminho_restore = os.path.join(diretorio_salvamento, "restore_automatico.fdb")
        
        # Executa todas as etapas da manutenção
        ManutencaoBancoFirebird.verificar_erros_banco(caminho_bd, texto_terminal)
        ManutencaoBancoFirebird.corrigir_erros_banco(caminho_bd, texto_terminal)
        ManutencaoBancoFirebird.Sweep_do_Banco(caminho_bd, texto_terminal)
        ManutencaoBancoFirebird.Realizar_Backup_Banco(caminho_bd, texto_terminal, caminho_backup)
        ManutencaoBancoFirebird.Realizar_Restore_Banco(texto_terminal, caminho_backup, caminho_restore)
        
        # Exibe mensagem de conclusão
        messagebox.showinfo("Concluído", "Processo de manutenção automática concluído com sucesso!")

class Aplicacao:
    def __init__(self, root):
        self.root = root
        self.root.title("FireDoctor PRO - 2.1.2 - GL Systems")
        self.root.geometry("600x600")

        # Frame principal
        frame = tk.Frame(root)
        frame.pack(pady=20)

        # Botões do menu
        botoes = [
            ("1. Verificar erros no banco de dados", lambda: ManutencaoBancoFirebird.verificar_erros_banco(ManutencaoBancoFirebird.obter_caminho_banco(), self.texto_terminal)),
            ("2. Corrigir erros no banco de dados", lambda: ManutencaoBancoFirebird.corrigir_erros_banco(ManutencaoBancoFirebird.obter_caminho_banco(), self.texto_terminal)),
            ("3. Limpar lixeira do banco de dados", lambda: ManutencaoBancoFirebird.Sweep_do_Banco(ManutencaoBancoFirebird.obter_caminho_banco(), self.texto_terminal)),
            ("4. Fazer backup do banco de dados", lambda: ManutencaoBancoFirebird.Realizar_Backup_Banco(ManutencaoBancoFirebird.obter_caminho_banco(), self.texto_terminal)),
            ("5. Restaurar backup do banco de dados", lambda: ManutencaoBancoFirebird.Realizar_Restore_Banco(self.texto_terminal)),
            ("6. Manutenção completa", lambda: ManutencaoBancoFirebird.Executar_Todas_Etapas(self.texto_terminal)),
            ("7. Manutenção Automática", lambda: ManutencaoBancoFirebird.ManutencaoAutomatica(self.texto_terminal)),
            ("8. Sair", root.quit)
        ]

        for texto, comando in botoes:
            botao = tk.Button(frame, text=texto, command=comando, width=40)
            botao.pack(pady=5)

        # Área de texto para exibir o terminal
        self.texto_terminal = scrolledtext.ScrolledText(root, wrap=tk.WORD, width=80, height=10)
        self.texto_terminal.pack(padx=10, pady=10, fill=tk.BOTH, expand=True)

        # Rótulo com o nome do desenvolvedor
        desenvolvedor = tk.Label(root, text="Desenvolvido por Gabriel Levi - IT Systems and Solutions", font=("Arial", 8))
        desenvolvedor.pack(side=tk.BOTTOM, pady=10)

# Executar a aplicação
if __name__ == "__main__":
    root = tk.Tk()
    app = Aplicacao(root)
    root.mainloop()