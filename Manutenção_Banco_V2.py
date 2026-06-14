import subprocess
import os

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
                inserir_caminho = input('Informe o caminho da pasta BIN do Firebird: ')
                if os.path.exists(inserir_caminho):
                    print('Diretório do Firebird acessado com sucesso.')
                    # Adiciona o diretório ao PATH temporariamente
                    os.environ["PATH"] += os.pathsep + inserir_caminho
                    return inserir_caminho
                else:
                    print(f'Erro: O diretório {inserir_caminho} não foi encontrado.')
                    return None
        except Exception as e:
            print(f'Erro ao acessar o diretório do Firebird: {e}')
            return None
    
    @staticmethod
    def obter_caminho_banco():
        caminho_bd_padrao = r'C:\Fortes\AC\AC.FDB'
        if not os.path.exists(caminho_bd_padrao):
            print(f'Erro: O arquivo {caminho_bd_padrao} não foi encontrado.')
            caminho_bd_padrao = input('Insira o caminho atual do banco de dados: ')
            if not os.path.exists(caminho_bd_padrao):
                print(f'Erro: O arquivo {caminho_bd_padrao} não foi encontrado.')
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
            print(f'Verificação de erros no banco foi processada: {resultado.stdout}')
        except subprocess.CalledProcessError as e:
            print(f'Erro ao verificar erros no banco de dados: {e.stderr}')
    
    @staticmethod
    def corrigir_erros_banco(caminho_bd):
        if not caminho_bd:
            return
        
        # Comando para corrigir erros no banco de dados
        try:
            comando = ['gfix', '-m', '-f', caminho_bd, '-user', 'sysdba', '-pass', 'masterkey']
            resultado = subprocess.run(comando, shell=True, check=True, text=True, capture_output=True)
            print(f'Correção de erros no banco de dados foi processada: {resultado.stdout}')
            print('Processo realizado com exito!')
        except subprocess.CalledProcessError as e:
            print(f'Erro ao corrigir erros no banco de dados: {e.stderr}')
            
    @staticmethod
    def Sweep_do_Banco(caminho_bd):
        if not caminho_bd:
            return
        
        # Comando para realizar o sweep no banco de dados. 
        try:
            comando = ['gfix', '-sweep', '-user', 'sysdba', '-pass', 'masterkey', caminho_bd]
            resultado = subprocess.run(comando, shell=True, check=True, text=True, capture_output=True)
            print('Sweep em processo no banco de dados, Aguarde!...')
            print(resultado.stdout)
            print('Concluido !')
        except subprocess.CalledProcessError as e:
            print(f'Erro ao limpar a lixeira do banco de dados: {e.stderr}')
        
    @staticmethod
    def criar_pasta_se_nao_existir(caminho_pasta):
        if not os.path.exists(caminho_pasta):
            try:
                os.makedirs(caminho_pasta)
                print(f'Pasta {caminho_pasta} criada com sucesso.')
            except Exception as e:
                print(f'Erro ao criar a pasta {caminho_pasta}: {e}')
                return False
        return True
    
    @staticmethod
    def Realizar_Backup_Banco(caminho_bd):
        if not caminho_bd:
            return
        
        caminho_bd_backup = r'C:\Fortes\AC\Dados\AC.FBK'
        caminho_pasta_dados = os.path.dirname(caminho_bd_backup)
        
        # Verifica e cria a pasta Dados se não existir
        if not ManutencaoBancoFirebird.criar_pasta_se_nao_existir(caminho_pasta_dados):
            return
        
        # Comando para realizar o backup do banco de dados. 
        try:
            comando = ['gbak', '-b', '-v', '-g', '-l', '-user', 'sysdba', '-pass', 'masterkey', caminho_bd, caminho_bd_backup]
            resultado = subprocess.run(comando, shell=True, check=True, text=True, capture_output=True)
            print('Backup do banco de dados está em processo, aguarde...')
            print(resultado.stdout)
            print('Concluido com sucesso!')
        except subprocess.CalledProcessError as e:
            print(f'Atenção! : Erro ao fazer backup do banco de dados. {e.stderr}')
            
    @staticmethod
    def Realizar_Restore_Banco():
        caminho_bd_backup = input('Insira o caminho do arquivo de backup (ex: C:\Fortes\AC\Dados\AC.FBK): ')
        caminho_bd_restore = input('Insira o caminho onde deseja restaurar o banco de dados (ex: C:\Fortes\AC\restore_DataBase\AC.FDB): ')
        
        # Verifica e cria a pasta de restauração se não existir
        caminho_pasta_restore = os.path.dirname(caminho_bd_restore)
        if not ManutencaoBancoFirebird.criar_pasta_se_nao_existir(caminho_pasta_restore):
            return
        
        # Comando para realizar restore do banco de dados.
        try:
            comando = ['gbak', '-r', '-v', '-p', '8192', '-user', 'sysdba', '-pass', 'masterkey', '-REP', caminho_bd_backup, caminho_bd_restore]
            resultado = subprocess.run(comando, shell=True, check=True, text=True, capture_output=True)
            print('Restauração do backup do banco esta em andamento, então aguarde ...')
            print(resultado.stdout)
            print('Realizado com sucesso!')
        
        except subprocess.CalledProcessError as e:
            print(f'Atenção!: Erro ao restaurar o backup do banco de dados {e.stderr}')
    
    @staticmethod
    def Executar_Todas_Etapas():
        print('Iniciando processo de manutenção completa do banco de dados, sente-se e aguarde!... ')
        ManutencaoBancoFirebird.acessar_diretorio_firebird()
        caminho_bd = ManutencaoBancoFirebird.obter_caminho_banco()
        if caminho_bd:
            ManutencaoBancoFirebird.verificar_erros_banco(caminho_bd)
            ManutencaoBancoFirebird.corrigir_erros_banco(caminho_bd)
            ManutencaoBancoFirebird.Sweep_do_Banco(caminho_bd)
            ManutencaoBancoFirebird.Realizar_Backup_Banco(caminho_bd)
            ManutencaoBancoFirebird.Realizar_Restore_Banco()
        print('Processo de manutenção completa do banco de dados foi concluida com sucesso.')
    
    @staticmethod
    def Menu():
        # Dicionário para simular switch-case
        opcoes = {
            '1': lambda: ManutencaoBancoFirebird.verificar_erros_banco(ManutencaoBancoFirebird.obter_caminho_banco()),
            '2': lambda: ManutencaoBancoFirebird.corrigir_erros_banco(ManutencaoBancoFirebird.obter_caminho_banco()),
            '3': lambda: ManutencaoBancoFirebird.Sweep_do_Banco(ManutencaoBancoFirebird.obter_caminho_banco()),
            '4': lambda: ManutencaoBancoFirebird.Realizar_Backup_Banco(ManutencaoBancoFirebird.obter_caminho_banco()),
            '5': ManutencaoBancoFirebird.Realizar_Restore_Banco,
            '6': ManutencaoBancoFirebird.Executar_Todas_Etapas,
            '7': lambda: print("Encerrando o programa...")
        }

        while True:
            print("\n--- Menu de Manutenção do Banco de Dados ---")
            print("1. Verificar erros no banco de dados")
            print("2. Corrigir erros no banco de dados")
            print("3. Limpar lixeira do banco de dados")
            print("4. Fazer backup do banco de dados")
            print("5. Restaurar backup do banco de dados")
            print("6. Executar todas as etapas")
            print("7. Sair")
            escolha = input("Escolha uma opção: ")

            if escolha in opcoes:
                opcoes[escolha]()
                if escolha == '7':
                    break
            else:
                print("Opção inválida. Tente novamente.")
        
        
# Exemplo de uso
if __name__ == "__main__":
    ManutencaoBancoFirebird.Menu()