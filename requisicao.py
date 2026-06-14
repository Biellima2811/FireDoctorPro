import fdb
import tkinter as tk
from tkinter import filedialog, messagebox, scrolledtext
import subprocess
import os

# Função para conectar ao banco de dados
def connect_to_db(db_path):
    try:
        conn = fdb.connect(dsn=db_path, user='SYSDBA', password='masterkey')
        return conn
    except Exception as e:
        log_message(f"Erro ao conectar ao banco de dados: {e}")
        return None

# Função para verificar índices desativados
def check_inactive_indexes(conn):
    cursor = conn.cursor()
    cursor.execute("""
        SELECT * FROM RDB$INDICES I
        WHERE I.RDB$UNIQUE_FLAG = 1
        AND I.RDB$INDEX_INACTIVE = 1
    """)
    result = cursor.fetchall()
    cursor.close()
    return result

# Função para reparar índices desativados
def repair_inactive_indexes(conn, index_name):
    cursor = conn.cursor()
    try:
        cursor.execute(f"""
            UPDATE RDB$INDICES SET RDB$INDEX_INACTIVE = 0 
            WHERE RDB$INDEX_NAME = '{index_name}'
        """)
        conn.commit()
        log_message(f"Índice {index_name} reativado com sucesso!")
    except Exception as e:
        log_message(f"Erro ao reativar índice: {e}")
    finally:
        cursor.close()

# Função para comparar a estrutura do banco de dados
def compare_database_structure(db1_path, db2_path, isql_path):
    try:
        log_message("Gerando script DDL para o banco 1...")
        subprocess.run([
            isql_path, db1_path, '-o', 'ddl_db1.sql', '-x', '-u', 'SYSDBA', '-p', 'masterkey'
        ], check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        log_message("Script DDL para o banco 1 gerado com sucesso!")

        log_message("Gerando script DDL para o banco 2...")
        subprocess.run([
            isql_path, db2_path, '-o', 'ddl_db2.sql', '-x', '-u', 'SYSDBA', '-p', 'masterkey'
        ], check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        log_message("Script DDL para o banco 2 gerado com sucesso!")

        log_message("Comparando scripts DDL...")
        with open('ddl_db1.sql', 'r') as file1, open('ddl_db2.sql', 'r') as file2:
            diff = set(file1.readlines()).symmetric_difference(set(file2.readlines()))
            if diff:
                log_message("Diferenças encontradas:")
                for line in diff:
                    log_message(line.strip())
            else:
                log_message("Nenhuma diferença encontrada.")
    except subprocess.CalledProcessError as e:
        log_message(f"Erro ao gerar scripts DDL: {e.stderr.decode()}")
    except Exception as e:
        log_message(f"Erro ao comparar scripts DDL: {e}")

# Função para testar a integridade das chaves estrangeiras
def test_integrity(conn):
    cursor = conn.cursor()
    try:
        cursor.execute("""
            SELECT FK_ORI.rdb$CONSTRAINT_NAME as FK_NAME,
                   FK_ORI.rdb$RELATION_NAME as FK_TAB,
                   IDX.rdb$FIELD_NAME as CAMPO_FK,
                   IDX.rdb$FIELD_POSITION,
                   IX.*
            FROM RDB$RELATION_CONSTRAINTS FK_ORI
            INNER JOIN RDB$INDEX_SEGMENTS IDX ON FK_ORI.rdb$CONSTRAINT_NAME = IDX.rdb$index_name
            INNER JOIN RDB$INDICES IX ON FK_ORI.rdb$CONSTRAINT_NAME = IX.RDB$INDEX_NAME
            WHERE FK_ORI.RDB$CONSTRAINT_TYPE = 'FOREIGN KEY' AND IX.rdb$index_inactive = 1
            ORDER BY FK_ORI.rdb$RELATION_NAME, FK_ORI.rdb$CONSTRAINT_NAME, IDX.rdb$FIELD_POSITION
        """)
        result = cursor.fetchall()
        if result:
            log_message("Problemas de integridade encontrados:")
            for row in result:
                log_message(f"FK: {row[0]}, Tabela: {row[1]}, Campo: {row[2]}, Posição: {row[3]}")
        else:
            log_message("Nenhum problema de integridade encontrado.")
    except Exception as e:
        log_message(f"Erro ao testar integridade: {e}")
    finally:
        cursor.close()

# Função para exibir mensagens no terminal de log
def log_message(message):
    log_text.insert(tk.END, message + "\n")
    log_text.see(tk.END)

# Função principal para a interface gráfica
def main():
    def select_db_file():
        file_path = filedialog.askopenfilename(filetypes=[("Firebird Database", "*.fdb")])
        db_path.set(file_path)

    def select_bin_folder():
        folder_path = filedialog.askdirectory()
        bin_path.set(folder_path)

    def check_indexes():
        conn = connect_to_db(db_path.get())
        if conn:
            result = check_inactive_indexes(conn)
            if result:
                log_message("Índices desativados encontrados!")
            else:
                log_message("Nenhum índice desativado encontrado!")
            conn.close()

    def repair_indexes():
        conn = connect_to_db(db_path.get())
        if conn:
            index_name = index_name_entry.get()
            repair_inactive_indexes(conn, index_name)
            conn.close()

    def compare_databases():
        db1_path = filedialog.askopenfilename(filetypes=[("Firebird Database", "*.fdb")], title="Selecione o banco de dados 1")
        db2_path = filedialog.askopenfilename(filetypes=[("Firebird Database", "*.fdb")], title="Selecione o banco de dados 2")
        if db1_path and db2_path:
            isql_path = os.path.join(bin_path.get(), 'isql.exe')
            compare_database_structure(db1_path, db2_path, isql_path)

    def run_integrity_test():
        conn = connect_to_db(db_path.get())
        if conn:
            test_integrity(conn)
            conn.close()

    root = tk.Tk()
    root.title("Firebird Database Manager")

    db_path = tk.StringVar()
    bin_path = tk.StringVar()

    tk.Label(root, text="Caminho do Banco de Dados:").grid(row=0, column=0, padx=10, pady=10)
    tk.Entry(root, textvariable=db_path, width=50).grid(row=0, column=1, padx=10, pady=10)
    tk.Button(root, text="Selecionar", command=select_db_file).grid(row=0, column=2, padx=10, pady=10)

    tk.Label(root, text="Caminho da Pasta Bin do Firebird:").grid(row=1, column=0, padx=10, pady=10)
    tk.Entry(root, textvariable=bin_path, width=50).grid(row=1, column=1, padx=10, pady=10)
    tk.Button(root, text="Selecionar", command=select_bin_folder).grid(row=1, column=2, padx=10, pady=10)

    tk.Button(root, text="Verificar Índices Desativados", command=check_indexes).grid(row=2, column=0, columnspan=3, pady=10)

    tk.Label(root, text="Nome do Índice para Reparar:").grid(row=3, column=0, padx=10, pady=10)
    index_name_entry = tk.Entry(root, width=30)
    index_name_entry.grid(row=3, column=1, padx=10, pady=10)
    tk.Button(root, text="Reparar Índice", command=repair_indexes).grid(row=3, column=2, padx=10, pady=10)

    tk.Button(root, text="Comparar Estrutura de Bancos", command=compare_databases).grid(row=4, column=0, columnspan=3, pady=10)

    tk.Button(root, text="Testar Integridade", command=run_integrity_test).grid(row=5, column=0, columnspan=3, pady=10)

    global log_text
    log_text = scrolledtext.ScrolledText(root, width=80, height=20)
    log_text.grid(row=6, column=0, columnspan=3, padx=10, pady=10)

    root.mainloop()

if __name__ == "__main__":
    main()