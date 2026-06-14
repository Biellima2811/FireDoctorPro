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
    def verificar_erros_banco(caminho_bd):
        if not caminho_bd:
            return
        
        # Comando para verificar erros no banco de dados
        try:
            comando = ['gfix', '-v', '-f', caminho_bd, '-user', 'sysdba', '-pass', 'masterkey']
            resultado = subprocess.run(comando, shell=True, check=True, text=True, capture_output=True)
            messagebox.showinfo("Mensagem", f'Verificação de erros no banco foi processada com sucesso. \n{resultado.stdout}')
        except subprocess.CalledProcessError as e:
            messagebox.showerror("Erro", f'Erro ao verificar erros no banco de dados:\n{e.stderr}')
    
    @staticmethod
    def corrigir_erros_banco(caminho_bd):
        if not caminho_bd:
            return
        
        # Comando para corrigir erros no banco de dados
        try:
            comando = ['gfix', '-m', '-f', caminho_bd, '-user', 'sysdba', '-pass', 'masterkey']
            resultado = subprocess.run(comando, shell=True, check=True, text=True, capture_output=True)
            messagebox.showinfo("Mensagem", f'Correção de erros no banco de dados foi processada com sucesso! \n{resultado.stdout}')
        except subprocess.CalledProcessError as e:
            messagebox.showerror("Erro", f'Erro ao corrigir erros no banco de dados:\n{e.stderr}')
            
    @staticmethod
    def Sweep_do_Banco(caminho_bd):
        if not caminho_bd:
            return
        
        # Comando para realizar o sweep no banco de dados. 
        try:
            comando = ['gfix', '-sweep', '-user', 'sysdba', '-pass', 'masterkey', caminho_bd]
            resultado = subprocess.run(comando, shell=True, check=True, text=True, capture_output=True)
            messagebox.showinfo("Mensagem",'Sweep no banco de dados realizado com sucesso!...\n' + resultado.stdout)
        except subprocess.CalledProcessError as e:
            messagebox.showerror("Erro", f'Erro ao limpar a lixeira do banco de dados:\n{e.stderr}')
        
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
    def Realizar_Backup_Banco(caminho_bd):
        if not caminho_bd:
            return
        
        caminho_bd_backup = filedialog.asksaveasfilename(defaultextension=".fbk", filetypes=[("Firebird Backup", "*.fbk")], title="Salvar backup como")
        if not caminho_bd_backup:
            return
        
        caminho_pasta_dados = os.path.dirname(caminho_bd_backup)
        
        # Verifica e cria a pasta Dados se não existir
        if not ManutencaoBancoFirebird.criar_pasta_se_nao_existir(caminho_pasta_dados):
            return
        
        # Janela para exibir a saída do terminal
        janela_terminal = tk.Toplevel()
        janela_terminal.title("Processo de Backup")
        texto_terminal = scrolledtext.ScrolledText(janela_terminal, wrap=tk.WORD, width=80, height=20)
        texto_terminal.pack(padx=10, pady=10)
        
        # Comando para realizar o backup do banco de dados. 
        try:
            comando = ['gbak', '-b', '-v', '-g', '-l', '-user', 'sysdba', '-pass', 'masterkey', caminho_bd, caminho_bd_backup]
            processo = subprocess.Popen(comando, shell=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
            
            while True:
                output = processo.stdout.readline()
                if output == '' and processo.poll() is not None:
                    break
                if output:
                    texto_terminal.insert(tk.END, output)
                    texto_terminal.yview(tk.END)
                    janela_terminal.update()
            
            processo.wait()
            if processo.returncode == 0:
                texto_terminal.insert(tk.END, "\nBackup concluído com sucesso!\n")
            else:
                texto_terminal.insert(tk.END, f"\nErro ao fazer backup do banco de dados:\n{processo.stderr.read()}\n")
        except Exception as e:
            texto_terminal.insert(tk.END, f"\nErro inesperado: {e}\n")
            
    @staticmethod
    def Realizar_Restore_Banco():
        caminho_bd_backup = filedialog.askopenfilename(title="Selecione o arquivo de backup", filetypes=[("Firebird Backup", "*.fbk")])
        if not caminho_bd_backup:
            return
        
        caminho_bd_restore = filedialog.asksaveasfilename(defaultextension=".fdb", filetypes=[("Firebird Database", "*.fdb")], title="Salvar banco restaurado como")
        if not caminho_bd_restore:
            return
        
        # Verifica e cria a pasta de restauração se não existir
        caminho_pasta_restore = os.path.dirname(caminho_bd_restore)
        if not ManutencaoBancoFirebird.criar_pasta_se_nao_existir(caminho_pasta_restore):
            return
        
        # Janela para exibir a saída do terminal
        janela_terminal = tk.Toplevel()
        janela_terminal.title("Processo de Restauração")
        texto_terminal = scrolledtext.ScrolledText(janela_terminal, wrap=tk.WORD, width=80, height=20)
        texto_terminal.pack(padx=10, pady=10)
        
        # Comando para realizar restore do banco de dados.
        try:
            comando = ['gbak', '-r', '-v', '-p', '8192', '-user', 'sysdba', '-pass', 'masterkey', '-REP', caminho_bd_backup, caminho_bd_restore]
            processo = subprocess.Popen(comando, shell=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
            
            while True:
                output = processo.stdout.readline()
                if output == '' and processo.poll() is not None:
                    break
                if output:
                    texto_terminal.insert(tk.END, output)
                    texto_terminal.yview(tk.END)
                    janela_terminal.update()
            
            processo.wait()
            if processo.returncode == 0:
                texto_terminal.insert(tk.END, "\nRestauração concluída com sucesso!\n")
            else:
                texto_terminal.insert(tk.END, f"\nErro ao restaurar o backup do banco de dados:\n{processo.stderr.read()}\n")
        except Exception as e:
            texto_terminal.insert(tk.END, f"\nErro inesperado: {e}\n")
    
    @staticmethod
    def Executar_Todas_Etapas():
        ManutencaoBancoFirebird.acessar_diretorio_firebird()
        caminho_bd = ManutencaoBancoFirebird.obter_caminho_banco()
        if caminho_bd:
            ManutencaoBancoFirebird.verificar_erros_banco(caminho_bd)
            ManutencaoBancoFirebird.corrigir_erros_banco(caminho_bd)
            ManutencaoBancoFirebird.Sweep_do_Banco(caminho_bd)
            ManutencaoBancoFirebird.Realizar_Backup_Banco(caminho_bd)
            ManutencaoBancoFirebird.Realizar_Restore_Banco()
        messagebox.showinfo("Concluído", "Processo de manutenção completa do banco de dados foi concluído com sucesso.")

class Aplicacao:
    def __init__(self, root):
        self.root = root
        self.root.title("Manutenção do Banco de Dados Firebird")
        self.root.geometry("500x400")

        # Frame principal
        frame = tk.Frame(root)
        frame.pack(pady=20)

        # Botões do menu
        botoes = [
            ("1. Verificar erros no banco de dados", lambda: ManutencaoBancoFirebird.verificar_erros_banco(ManutencaoBancoFirebird.obter_caminho_banco())),
            ("2. Corrigir erros no banco de dados", lambda: ManutencaoBancoFirebird.corrigir_erros_banco(ManutencaoBancoFirebird.obter_caminho_banco())),
            ("3. Limpar lixeira do banco de dados", lambda: ManutencaoBancoFirebird.Sweep_do_Banco(ManutencaoBancoFirebird.obter_caminho_banco())),
            ("4. Fazer backup do banco de dados", lambda: ManutencaoBancoFirebird.Realizar_Backup_Banco(ManutencaoBancoFirebird.obter_caminho_banco())),
            ("5. Restaurar backup do banco de dados", ManutencaoBancoFirebird.Realizar_Restore_Banco),
            ("6. Manutenção completa", ManutencaoBancoFirebird.Executar_Todas_Etapas),
            ("7. Sair", root.quit)
        ]

        for texto, comando in botoes:
            botao = tk.Button(frame, text=texto, command=comando, width=40)
            botao.pack(pady=5)

        # Rótulo com o nome do desenvolvedor
        desenvolvedor = tk.Label(root, text="Desenvolvido por Gabriel Levi - IT Systems and Solutions", font=("Arial", 8))
        desenvolvedor.pack(side=tk.BOTTOM, pady=10)

# Executar a aplicação
if __name__ == "__main__":
    root = tk.Tk()
    app = Aplicacao(root)
    root.mainloop()