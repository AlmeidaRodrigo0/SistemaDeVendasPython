import tkinter as tk
from tkinter import ttk, messagebox
from db_manager import DBManager

class ProdutoView:
    def __init__(self, master, db_manager):
        self.master = master
        self.db = db_manager
        self.frame = ttk.Frame(master, padding="10")

        ttk.Label(self.frame, text=" Cadastro de Produtos", font=("Arial", 14, "bold")).pack(pady=10)

        self._criar_formulario()
        self._criar_tabela_produtos()
        self.carregar_produtos()

    def _criar_formulario(self):
        form_frame = ttk.Frame(self.frame)
        form_frame.pack(pady=10)

        ttk.Label(form_frame, text="Descrição:").grid(row=0, column=0, padx=5, pady=5, sticky='w')
        self.descricao_var = tk.StringVar()
        ttk.Entry(form_frame, textvariable=self.descricao_var, width=40).grid(row=0, column=1, padx=5, pady=5)

        ttk.Label(form_frame, text="Preço (R$):").grid(row=1, column=0, padx=5, pady=5, sticky='w')
        self.preco_var = tk.StringVar()
        ttk.Entry(form_frame, textvariable=self.preco_var, width=15).grid(row=1, column=1, padx=5, pady=5, sticky='w')
        
        ttk.Button(form_frame, text="Salvar Produto", command=self.salvar_produto).grid(row=2, column=0, columnspan=2, pady=10)

    def _criar_tabela_produtos(self):
        columns = ('#1', '#2', '#3') 
        self.tabela_produtos = ttk.Treeview(self.frame, columns=columns, show='headings')
        self.tabela_produtos.heading('#1', text='ID')
        self.tabela_produtos.heading('#2', text='Descrição')
        self.tabela_produtos.heading('#3', text='Preço')
        
        self.tabela_produtos.column('#1', width=80, anchor='center')
        self.tabela_produtos.column('#2', width=250)
        self.tabela_produtos.column('#3', width=100, anchor='center')
        
        vsb = ttk.Scrollbar(self.frame, orient="vertical", command=self.tabela_produtos.yview)
        vsb.pack(side='right', fill='y')
        self.tabela_produtos.configure(yscrollcommand=vsb.set)
        
        self.tabela_produtos.pack(fill='both', expand=True)

    def carregar_produtos(self):
        for item in self.tabela_produtos.get_children():
            self.tabela_produtos.delete(item)
            
        produtos = self.db.buscar_dados("SELECT id_produto, descricao, preco FROM produto ORDER BY descricao")
        
        for produto in produtos:
            # Formata o preço para exibição com 2 casas decimais
            display_produto = list(produto)
            display_produto[2] = f"R$ {produto[2]:.2f}"
            self.tabela_produtos.insert('', tk.END, values=tuple(display_produto))

    def salvar_produto(self):
        descricao = self.descricao_var.get()
        preco_str = self.preco_var.get().replace(',', '.') # Permite usar vírgula como decimal
        
        if not descricao or not preco_str:
            messagebox.showerror("Erro", "Descrição e Preço são obrigatórios.")
            return

        try:
            # Validação para garantir que o preço é um número float
            preco = float(preco_str)
            
            self.db.executar_query(
                "INSERT INTO produto (descricao, preco) VALUES (?, ?)", 
                (descricao, preco)
            )
            messagebox.showinfo("Sucesso", "Produto cadastrado com sucesso!")
            
            self.descricao_var.set("")
            self.preco_var.set("")
            self.carregar_produtos()

        except ValueError:
            messagebox.showerror("Erro de Validação", "O campo Preço deve ser um valor numérico válido.")
        except Exception as e:
            messagebox.showerror("Erro no DB", f"Não foi possível salvar o produto: {e}")