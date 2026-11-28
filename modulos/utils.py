"""
Funções utilitárias para a interface gráfica.
"""

import tkinter as tk


def centralizar_janela(janela_filha, janela_pai):
    """
    Centraliza uma janela filha em relação à janela pai.
    
    Args:
        janela_filha: Janela Toplevel que será centralizada
        janela_pai: Janela pai (Tk) como referência
    """
    janela_filha.update_idletasks()
    
    largura_filha = janela_filha.winfo_width()
    altura_filha = janela_filha.winfo_height()
    
    largura_pai = janela_pai.winfo_width()
    altura_pai = janela_pai.winfo_height()
    x_pai = janela_pai.winfo_x()
    y_pai = janela_pai.winfo_y()
    
    x = x_pai + (largura_pai // 2) - (largura_filha // 2)
    y = y_pai + (altura_pai // 2) - (altura_filha // 2)
    
    janela_filha.geometry(f"+{x}+{y}")

def centralizar_janela_p(janela, escala):
    """
    Centraliza a janela principal na tela com base em uma escala.
    
    Argumentos:
        janela: Janela Tk que será centralizada
        escala: Fator de escala para determinar o tamanho da janela
    """
    largura_tela = janela.winfo_screenwidth()
    altura_tela = janela.winfo_screenheight()
    
    largura_janela = int(largura_tela * escala)
    altura_janela = int(altura_tela * escala)
    
    x = (largura_tela // 2) - (largura_janela // 2)
    y = (altura_tela // 2) - (altura_janela // 2)
    
    janela.geometry(f"{largura_janela}x{altura_janela}+{x}+{y}")