import tkinter as tk
from tkinter import ttk, messagebox
from db_manager import DBManager

class ClienteView:
    def __init__(self, master, db_manager):
        self.master = master
        self.db = db_manager
        self.frame = ttk.Frame(master, padding="10")

        ttk.Label(self.frame, text=" Cadastro de Clientes", font=("Arial", 14, "bold")).pack(pady=10)

        self._criar_formulario()
        self._criar_tabela_clientes()
        self.carregar_clientes()

    def _criar_formulario(self):
        form_frame = ttk.Frame(self.frame)
        form_frame.pack(pady=10)

        ttk.Label(form_frame, text="Nome:").grid(row=0, column=0, padx=5, pady=5, sticky='w')
        self.nome_var = tk.StringVar()
        ttk.Entry(form_frame, textvariable=self.nome_var, width=40).grid(row=0, column=1, padx=5, pady=5)

        ttk.Label(form_frame, text="Telefone:").grid(row=1, column=0, padx=5, pady=5, sticky='w')
        self.tel_var = tk.StringVar()
        ttk.Entry(form_frame, textvariable=self.tel_var, width=40).grid(row=1, column=1, padx=5, pady=5)
        
        ttk.Button(form_frame, text="Salvar Cliente", command=self.salvar_cliente).grid(row=2, column=0, columnspan=2, pady=10)

    def _criar_tabela_clientes(self):
        columns = ('#1', '#2', '#3') 
        self.tabela_clientes = ttk.Treeview(self.frame, columns=columns, show='headings')
        self.tabela_clientes.heading('#1', text='ID')
        self.tabela_clientes.heading('#2', text='Nome')
        self.tabela_clientes.heading('#3', text='Telefone')
        
        self.tabela_clientes.column('#1', width=80, anchor='center')
        self.tabela_clientes.column('#2', width=250)
        self.tabela_clientes.column('#3', width=150, anchor='center')
        
        vsb = ttk.Scrollbar(self.frame, orient="vertical", command=self.tabela_clientes.yview)
        vsb.pack(side='right', fill='y')
        self.tabela_clientes.configure(yscrollcommand=vsb.set)
        
        self.tabela_clientes.pack(fill='both', expand=True)

    def carregar_clientes(self):
        for item in self.tabela_clientes.get_children():
            self.tabela_clientes.delete(item)
            
        clientes = self.db.buscar_dados("SELECT id_cliente, nome, telefone FROM cliente ORDER BY nome")
        
        for cliente in clientes:
            self.tabela_clientes.insert('', tk.END, values=cliente)

    def salvar_cliente(self):
        nome = self.nome_var.get()
        telefone = self.tel_var.get()
        
        if not nome:
            messagebox.showerror("Erro", "O nome do cliente é obrigatório.")
            return

        try:
            self.db.executar_query(
                "INSERT INTO cliente (nome, telefone) VALUES (?, ?)", 
                (nome, telefone)
            )
            messagebox.showinfo("Sucesso", "Cliente cadastrado com sucesso!")
            
            self.nome_var.set("")
            self.tel_var.set("")
            self.carregar_clientes()

        except Exception as e:
            messagebox.showerror("Erro no DB", f"Não foi possível salvar o cliente: {e}")