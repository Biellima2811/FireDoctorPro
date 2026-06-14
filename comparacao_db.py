import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import subprocess
import os

def select_db(entry_widget):
    file_path = filedialog.askopenfilename(filetypes=[("Firebird Databases", "*.fdb")])
    if file_path:
        entry_widget.delete(0, tk.END)
        entry_widget.insert(0, file_path)

def extract_metadata(db_path, output_file):
    isql_path = "C:\\Fortes\\Firebird_2_5\\bin\\isql.exe"  # Ajuste o caminho conforme necessário
    command = f'"{isql_path}" -u sysdba -p masterkey -x "{db_path}" > "{output_file}"'
    result = subprocess.run(command, shell=True, capture_output=True, text=True)
    if result.returncode != 0:
        messagebox.showerror("Erro", f"Falha ao extrair metadados:\n{result.stderr}")

def compare_files(file1, file2):
    with open(file1, 'r', encoding='latin-1') as f1, open(file2, 'r', encoding='latin-1') as f2:
        lines1 = f1.readlines()
        lines2 = f2.readlines()
    
    differences = []
    for i, (line1, line2) in enumerate(zip(lines1, lines2)):
        if line1.strip() != line2.strip():
            differences.append((i + 1, line1.strip(), line2.strip()))
    
    return differences

def compare_databases():
    db1 = entry_db1.get()
    db2 = entry_db2.get()
    
    if not db1 or not db2:
        messagebox.showwarning("Aviso", "Selecione os dois bancos de dados.")
        return
    
    metadata1 = "metadata_db1.sql"
    metadata2 = "metadata_db2.sql"
    
    extract_metadata(db1, metadata1)
    extract_metadata(db2, metadata2)
    
    if os.path.getsize(metadata1) == 0 or os.path.getsize(metadata2) == 0:
        messagebox.showerror("Erro", "A extração de metadados falhou. Verifique o Firebird e os caminhos dos bancos.")
        return
    
    differences = compare_files(metadata1, metadata2)
    
    for row in tree.get_children():
        tree.delete(row)
    
    if differences:
        for diff in differences:
            tree.insert("", "end", values=(diff[0], diff[1], diff[2]))
        messagebox.showwarning("Diferenças encontradas", f"Foram encontradas {len(differences)} diferenças nos bancos.")
    else:
        messagebox.showinfo("Comparação", "Os bancos são idênticos.")

# Configuração da interface
root = tk.Tk()
root.title("Comparador de Bancos Firebird")
root.geometry("600x400")

frame = tk.Frame(root)
frame.pack(pady=10, padx=10, fill="both", expand=True)

tk.Label(frame, text="Banco de Dados 1:").pack()
entry_db1 = tk.Entry(frame, width=50)
entry_db1.pack()
tk.Button(frame, text="Selecionar", command=lambda: select_db(entry_db1)).pack()

tk.Label(frame, text="Banco de Dados 2:").pack()
entry_db2 = tk.Entry(frame, width=50)
entry_db2.pack()
tk.Button(frame, text="Selecionar", command=lambda: select_db(entry_db2)).pack()

tk.Button(frame, text="Comparar", command=compare_databases).pack(pady=10)

# Tabela para exibir diferenças
tree = ttk.Treeview(root, columns=("Linha", "Banco 1", "Banco 2"), show="headings")
tree.heading("Linha", text="Linha")
tree.heading("Banco 1", text="Banco 1")
tree.heading("Banco 2", text="Banco 2")
tree.pack(fill="both", expand=True)

root.mainloop()
