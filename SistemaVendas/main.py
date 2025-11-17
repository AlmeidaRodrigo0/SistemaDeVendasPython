import tkinter as tk
from tkinter import ttk, messagebox
from db_manager import DBManager
from cliente_view import ClienteView
from produto_view import ProdutoView
from pedido_view import PedidoView

class AppVendas(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Sistema de Vendas - Nível 5º Período ADS")
        self.geometry("900x650") # Ajustado o tamanho da janela
        
        self.db_manager = DBManager()
        
        self.container_frame = ttk.Frame(self)
        self.container_frame.pack(fill="both", expand=True)

        self.views = {} 
        
        self._criar_menu_bar()
        self.mostrar_view("Pedidos") # Inicia na tela de pedidos (ou onde você preferir)

    def _criar_menu_bar(self):
        menu_bar = tk.Menu(self)
        self.config(menu=menu_bar)

        # Menu Módulos (Navegação)
        menu_navegacao = tk.Menu(menu_bar, tearoff=0)
        menu_navegacao.add_command(label="Clientes", command=lambda: self.mostrar_view("Clientes"))
        menu_navegacao.add_command(label="Produtos", command=lambda: self.mostrar_view("Produtos"))
        menu_navegacao.add_command(label="Pedidos", command=lambda: self.mostrar_view("Pedidos"))
        menu_bar.add_cascade(label="Módulos", menu=menu_navegacao)

        # Menu Ajuda
        menu_ajuda = tk.Menu(menu_bar, tearoff=0)
        menu_ajuda.add_command(label="Sobre", command=self.mostrar_creditos)
        menu_ajuda.add_command(label="Sair", command=self.quit)
        menu_bar.add_cascade(label="Ajuda", menu=menu_ajuda)

    def mostrar_view(self, nome_view):
        # Esconde a view atualmente visível
        for frame in self.container_frame.winfo_children():
            frame.pack_forget()

        # Cria a view se ainda não existir
        if nome_view not in self.views:
            if nome_view == "Clientes":
                self.views[nome_view] = ClienteView(self.container_frame, self.db_manager)
            elif nome_view == "Produtos":
                self.views[nome_view] = ProdutoView(self.container_frame, self.db_manager)
            elif nome_view == "Pedidos":
                self.views[nome_view] = PedidoView(self.container_frame, self.db_manager)
        
        # Recarrega dados sensíveis (Clientes e Produtos) na tela de Pedidos
        if nome_view == "Pedidos":
            self.views[nome_view].carregar_clientes() 
            self.views[nome_view].carregar_produtos() 

        # Exibe a view desejada
        if nome_view in self.views:
            self.views[nome_view].frame.pack(fill='both', expand=True)

    def mostrar_creditos(self):
        creditos_text = (
            "Título do Projeto: Sistema Integrado de Vendas\n\n"
            "Descrição da Aplicação:\n"
            "Esta aplicação gerencia o cadastro de Clientes, Produtos e o registro de Pedidos, "
            "incluindo o cálculo de total por item. Utiliza 3 tabelas relacionadas "
            "em SQLite com interface Tkinter. (Desafio 4).\n\n"
            "Desenvolvido por:\n"
            "* [Nome do Integrante 1] - Contribuição: DBManager e Telas de Cadastro (Cliente/Produto)\n"
            "* [Nome do Integrante 2] - Contribuição: PedidoView (Lógica de Cálculo e 3 Joins)\n"
            "* [Nome do Integrante 3] - Contribuição: Main/Menus e Treeview/Tabelas"
        )
        messagebox.showinfo("Ajuda - Créditos", creditos_text)


if __name__ == "__main__":
    app = AppVendas()
    app.mainloop()
    app.db_manager.fechar()