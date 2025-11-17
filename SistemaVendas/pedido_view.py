import tkinter as tk
from tkinter import ttk, messagebox
from db_manager import DBManager
from datetime import date # Para usar a data atual no pedido

class PedidoView:
    def cancelar_pedido(self):
        # 1. Obter item selecionado na tabela
        item_selecionado = self.tabela_pedidos.selection()
        
        if not item_selecionado:
            messagebox.showwarning("Aviso", "Selecione um pedido na tabela para cancelar.")
            return

        # Obter os valores da linha selecionada (o primeiro valor é o ID)
        valores = self.tabela_pedidos.item(item_selecionado, 'values')
        id_pedido = valores[0]
        
        # 2. Confirmação do Usuário
        confirmar = messagebox.askyesno(
            "Confirmação de Cancelamento", 
            f"Tem certeza que deseja cancelar o Pedido ID {id_pedido} do cliente {valores[1]}?"
        )

        if confirmar:
            try:
                # 3. Executar a exclusão no banco de dados
                self.db.executar_query("DELETE FROM pedido WHERE id_pedido = ?", (id_pedido,))
                
                messagebox.showinfo("Sucesso", f"Pedido ID {id_pedido} cancelado com sucesso!")
                
                # 4. Recarregar a lista
                self.carregar_pedidos()

            except Exception as e:
                messagebox.showerror("Erro de Exclusão", f"Não foi possível cancelar o pedido: {e}")
                
    def __init__(self, master, db_manager):
        self.master = master
        self.db = db_manager
        self.frame = ttk.Frame(master, padding="10")

        ttk.Label(self.frame, text=" Cadastro de Pedidos", font=("Arial", 14, "bold")).pack(pady=10)

        # Variáveis de controle
        self.preco_unitario = 0.0 
        self._criar_formulario()
        self._criar_tabela_pedidos()

        self.carregar_clientes()
        self.carregar_produtos()
        self.carregar_pedidos()

    def _criar_formulario(self):
        form_frame = ttk.Frame(self.frame)
        form_frame.pack(pady=10)

        # Cliente
        ttk.Label(form_frame, text="Cliente:").grid(row=0, column=0, padx=5, pady=5, sticky='w')
        self.cliente_combobox = ttk.Combobox(form_frame, state='readonly', width=30)
        self.cliente_combobox.grid(row=0, column=1, padx=5, pady=5)
        self.clientes_map = {} 
        
        # Produto
        ttk.Label(form_frame, text="Produto:").grid(row=1, column=0, padx=5, pady=5, sticky='w')
        self.produto_combobox = ttk.Combobox(form_frame, state='readonly', width=30)
        self.produto_combobox.grid(row=1, column=1, padx=5, pady=5)
        self.produtos_map = {} 
        self.produto_combobox.bind("<<ComboboxSelected>>", self._atualizar_preco)
        
        # Quantidade
        ttk.Label(form_frame, text="Quantidade:").grid(row=2, column=0, padx=5, pady=5, sticky='w')
        self.quantidade_var = tk.StringVar(value="1")
        self.quantidade_entry = ttk.Entry(form_frame, textvariable=self.quantidade_var, width=10)
        self.quantidade_entry.grid(row=2, column=1, padx=5, pady=5, sticky='w')
        self.quantidade_entry.bind("<KeyRelease>", self._calcular_total)
        
        # Total
        ttk.Label(form_frame, text="Total:").grid(row=3, column=0, padx=5, pady=5, sticky='w')
        self.total_label = ttk.Label(form_frame, text="R$ 0.00", font=("Arial", 12, "bold"))
        self.total_label.grid(row=3, column=1, padx=5, pady=5, sticky='w')
        
        # Botão Registrar Pedido
        ttk.Button(form_frame, text="Registrar Pedido", command=self.salvar_pedido).grid(row=4, column=0, columnspan=2, pady=10)
        
        # Novo Botão de Cancelamento
        ttk.Button(self.frame, text="CANCELAR PEDIDO SELECIONADO", command=self.cancelar_pedido, 
                   style='Danger.TButton').pack(pady=5)
        
        # Nota: 'Danger.TButton' é apenas uma sugestão de estilo, se você tiver temas ttk instalados. 
        # Caso contrário, use apenas 'ttk.Button'

    def _criar_tabela_pedidos(self):
        columns = ('#1', '#2', '#3', '#4', '#5', '#6')
        self.tabela_pedidos = ttk.Treeview(self.frame, columns=columns, show='headings')
        self.tabela_pedidos.heading('#1', text='ID Pedido')
        self.tabela_pedidos.heading('#2', text='Cliente')
        self.tabela_pedidos.heading('#3', text='Produto')
        self.tabela_pedidos.heading('#4', text='Qtd.')
        self.tabela_pedidos.heading('#5', text='Total')
        self.tabela_pedidos.heading('#6', text='Data')
        
        self.tabela_pedidos.column('#1', width=60, anchor='center')
        self.tabela_pedidos.column('#4', width=50, anchor='center')
        self.tabela_pedidos.column('#5', width=80, anchor='center')
        self.tabela_pedidos.column('#6', width=80, anchor='center')
        
        vsb = ttk.Scrollbar(self.frame, orient="vertical", command=self.tabela_pedidos.yview)
        vsb.pack(side='right', fill='y')
        self.tabela_pedidos.configure(yscrollcommand=vsb.set)
        
        self.tabela_pedidos.pack(fill='both', expand=True)

    def carregar_clientes(self):
        clientes = self.db.buscar_dados("SELECT id_cliente, nome FROM cliente ORDER BY nome")
        nomes_clientes = []
        self.clientes_map = {}
        for id_cliente, nome in clientes:
            nomes_clientes.append(nome)
            self.clientes_map[nome] = id_cliente
        self.cliente_combobox['values'] = nomes_clientes
        if nomes_clientes:
            self.cliente_combobox.current(0) 

    def carregar_produtos(self):
        # Busca ID, Descrição e PREÇO
        produtos = self.db.buscar_dados("SELECT id_produto, descricao, preco FROM produto ORDER BY descricao")
        descricoes_produtos = []
        self.produtos_map = {}
        for id_produto, descricao, preco in produtos:
            descricoes_produtos.append(descricao)
            self.produtos_map[descricao] = {'id': id_produto, 'preco': preco}
        self.produto_combobox['values'] = descricoes_produtos
        if descricoes_produtos:
            self.produto_combobox.current(0)
            self._atualizar_preco() # Atualiza o preço inicial

    def _atualizar_preco(self, event=None):
        # Atualiza o preço unitário quando um produto é selecionado
        produto_desc = self.produto_combobox.get()
        info_produto = self.produtos_map.get(produto_desc, {'preco': 0.0})
        self.preco_unitario = info_produto['preco']
        self._calcular_total() # Recalcula o total com o novo preço

    def _calcular_total(self, event=None):
        try:
            quantidade = int(self.quantidade_var.get())
            if quantidade < 1:
                quantidade = 1
                self.quantidade_var.set("1")
                
            total = quantidade * self.preco_unitario
            self.total_label.config(text=f"R$ {total:.2f}")
        except ValueError:
            self.total_label.config(text="R$ 0.00")
            
    def carregar_pedidos(self):
        for item in self.tabela_pedidos.get_children():
            self.tabela_pedidos.delete(item)
            
        # Join de 3 tabelas para exibição!
        query = """
            SELECT 
                p.id_pedido, 
                c.nome AS cliente_nome, 
                pr.descricao AS produto_desc, 
                p.quantidade, 
                p.total_item, 
                p.data_pedido
            FROM pedido p
            JOIN cliente c ON p.id_cliente = c.id_cliente
            JOIN produto pr ON p.id_produto = pr.id_produto
            ORDER BY p.id_pedido DESC
        """
        pedidos = self.db.buscar_dados(query)
        
        for pedido in pedidos:
            # Formata o total para exibição
            display_pedido = list(pedido)
            display_pedido[4] = f"R$ {pedido[4]:.2f}"
            self.tabela_pedidos.insert('', tk.END, values=tuple(display_pedido))

    def salvar_pedido(self):
        cliente_nome = self.cliente_combobox.get()
        produto_desc = self.produto_combobox.get()
        
        try:
            quantidade = int(self.quantidade_var.get())
            total_item = quantidade * self.preco_unitario
            data_pedido = date.today().isoformat() # Data no formato YYYY-MM-DD
            
            id_cliente = self.clientes_map.get(cliente_nome)
            info_produto = self.produtos_map.get(produto_desc)
            id_produto = info_produto['id']

            if not id_cliente or not id_produto:
                 messagebox.showerror("Erro de Cadastro", "Selecione um Cliente e um Produto válidos.")
                 return

            self.db.executar_query(
                "INSERT INTO pedido (data_pedido, quantidade, total_item, id_cliente, id_produto) VALUES (?, ?, ?, ?, ?)", 
                (data_pedido, quantidade, total_item, id_cliente, id_produto)
            )
            messagebox.showinfo("Sucesso", f"Pedido no valor de R$ {total_item:.2f} registrado!")
            
            # Reset e Recarregar
            self.quantidade_var.set("1")
            self._calcular_total() 
            self.carregar_pedidos()

        except ValueError:
            messagebox.showerror("Erro de Validação", "A quantidade deve ser um número inteiro.")
        except Exception as e:
            messagebox.showerror("Erro no DB", f"Não foi possível registrar o pedido: {e}")