"""
Funções utilitárias para a interface gráfica.
"""

import tkinter as tk
import tkinter.ttk as tk2
import ttkbootstrap as ttkb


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


def dimensionar_modal(modal, proporcao=0.5):
    """Dimensiona o modal proporcionalmente ao elemento pai."""
    pai = modal.master
    pai.update_idletasks()
    largura = int(pai.winfo_width() * proporcao)
    altura = int(pai.winfo_height() * proporcao)
    modal.geometry(f"{largura}x{altura}")


def centralizar_modal(modal):
    """Centraliza o modal em relação ao elemento pai."""
    pai = modal.master
    pai.update_idletasks()
    modal.update_idletasks()
    x = pai.winfo_rootx() + (pai.winfo_width() - modal.winfo_width()) // 2
    y = pai.winfo_rooty() + (pai.winfo_height() - modal.winfo_height()) // 2
    modal.geometry(f"+{x}+{y}")

