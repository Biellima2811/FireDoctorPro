import tkinter as tk
from tkinter import messagebox
import subprocess
import socket

def executar_comando(comando):
    processo = subprocess.Popen(comando, stdout=subprocess.PIPE, stderr=subprocess.PIPE, shell=True)
    saida, erro = processo.communicate()
    # Tenta decodificar usando 'utf-8', mas ignora erros se não for possível
    return saida.decode('utf-8', errors='ignore'), erro.decode('utf-8', errors='ignore')

def atualizar_saida(texto):
    texto_resultado.insert(tk.END, texto)  # Insere o texto na área de saída
    texto_resultado.see(tk.END)  # Rola automaticamente para a última linha
    texto_resultado.update()  # Atualiza a interface

def teste_ping():
    host = entrada_ip.get()
    if not host:
        messagebox.showwarning("Aviso", "Por favor, insira um endereço IP para testar o ping.")
        return
    saida, erro = executar_comando(f"ping {host}")
    atualizar_saida(saida)
    atualizar_saida(erro)

def teste_porta():
    host = entrada_ip.get()
    porta = entrada_porta.get()
    if not host or not porta:
        messagebox.showwarning("Aviso", "Por favor, insira um endereço IP e uma porta para testar a conexão.")
        return
    try:
        porta = int(porta)  # Converte a porta para inteiro
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(2)  # Define um timeout de 2 segundos
        resultado = sock.connect_ex((host, porta))  # Tenta conectar
        if resultado == 0:
            atualizar_saida(f"Conexão com {host}:{porta} foi bem-sucedida.\n")
        else:
            atualizar_saida(f"Conexão com {host}:{porta} falhou.\n")
        sock.close()
    except ValueError:
        atualizar_saida("Por favor, insira uma porta válida (número).\n")
    except Exception as e:
        atualizar_saida(f"Erro ao testar a porta: {e}\n")

def verificar_disco():
    disco = entrada_disco.get()
    if not disco:
        messagebox.showwarning("Aviso", "Por favor, insira uma unidade de disco (ex: C:) para verificar.")
        return
    opcoes = []
    if var_f.get():
        opcoes.append("/f")  # Corrigir erros no sistema de arquivos
    if var_r.get():
        opcoes.append("/r")  # Localizar setores defeituosos e recuperar informações
    if var_x.get():
        opcoes.append("/x")  # Forçar a desmontagem do volume antes de verificar
    comando = f"chkdsk {disco} {' '.join(opcoes)}"
    saida, erro = executar_comando(comando)
    atualizar_saida(saida)
    atualizar_saida(erro)

app = tk.Tk()
app.title("Ferramentas de Sistema")

# Frame principal
frame_principal = tk.Frame(app)
frame_principal.pack(padx=10, pady=10)

# Testar Conexão
frame_conexao = tk.LabelFrame(frame_principal, text="Testar Conexão", padx=10, pady=10)
frame_conexao.grid(row=0, column=0, padx=5, pady=5, sticky="ew")

tk.Label(frame_conexao, text="Endereço IP:").grid(row=0, column=0, sticky="w")
entrada_ip = tk.Entry(frame_conexao, width=20)
entrada_ip.grid(row=0, column=1, padx=5, pady=5)

tk.Label(frame_conexao, text="Porta:").grid(row=1, column=0, sticky="w")
entrada_porta = tk.Entry(frame_conexao, width=20)
entrada_porta.grid(row=1, column=1, padx=5, pady=5)

tk.Button(frame_conexao, text="Pingar", command=teste_ping).grid(row=2, column=0, pady=5)
tk.Button(frame_conexao, text="Testar Porta", command=teste_porta).grid(row=2, column=1, pady=5)

# Verificação de Disco
frame_disco = tk.LabelFrame(frame_principal, text="Verificação de Disco", padx=10, pady=10)
frame_disco.grid(row=1, column=0, padx=5, pady=5, sticky="ew")

tk.Label(frame_disco, text="Disco (ex: C:):").grid(row=0, column=0, sticky="w")
entrada_disco = tk.Entry(frame_disco, width=20)
entrada_disco.grid(row=0, column=1, padx=5, pady=5)

var_f = tk.BooleanVar()
var_r = tk.BooleanVar()
var_x = tk.BooleanVar()

tk.Checkbutton(frame_disco, text="/f - Corrigir erros no sistema de arquivos", variable=var_f).grid(row=1, column=0, columnspan=2, sticky="w")
tk.Checkbutton(frame_disco, text="/r - Localizar setores defeituosos e recuperar informações", variable=var_r).grid(row=2, column=0, columnspan=2, sticky="w")
tk.Checkbutton(frame_disco, text="/x - Forçar a desmontagem do volume antes de verificar", variable=var_x).grid(row=3, column=0, columnspan=2, sticky="w")

tk.Button(frame_disco, text="Verificar Disco", command=verificar_disco).grid(row=4, column=0, columnspan=2, pady=5)

# Resultado
frame_resultado = tk.LabelFrame(frame_principal, text="Resultado", padx=10, pady=10)
frame_resultado.grid(row=2, column=0, padx=5, pady=5, sticky="ew")

texto_resultado = tk.Text(frame_resultado, height=10, width=80)
texto_resultado.pack(padx=5, pady=5)

app.mainloop()