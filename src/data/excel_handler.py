import pandas as pd
import os
import logging
import time
from typing import List, Dict, Any
from pathlib import Path
from slugify import slugify 
import numpy as np 
# Imports OpenPyxl
from openpyxl import load_workbook
from openpyxl.drawing.image import Image as OpenPyxlImage 
from openpyxl.utils import get_column_letter
from openpyxl.styles import PatternFill, Border, Side, Alignment, Font 
from openpyxl.cell import Cell 

logger = logging.getLogger('RPA_Main')

# --- Constantes de Estilo OpenPyxl (Cores, Bordas e Alinhamento) ---
COLOR_HEADER_BG = "00008B"
COLOR_HEADER_FG = "FFFFFF"

COLOR_ALT_ROW_BG = "D9E1F2" 
COLOR_DEFAULT_BG = "FFFFFF"

BORDER_COLOR_OPAQUE_GREY = "BFBFBF" 
BORDER_STYLE_THIN_OPAQUE_GREY = Side(border_style="thin", color=BORDER_COLOR_OPAQUE_GREY) 
BORDER_STYLE_NONE = Side(border_style="thin", color="FFFFFF") 

# Borda para Linhas de Dados E CABEÇALHO (agora cinza)
FULL_BORDER_GREY_OPAQUE = Border(top=BORDER_STYLE_THIN_OPAQUE_GREY, bottom=BORDER_STYLE_THIN_OPAQUE_GREY, left=BORDER_STYLE_THIN_OPAQUE_GREY, right=BORDER_STYLE_THIN_OPAQUE_GREY)
# Borda Branca (mantida, mas não será usada para o cabeçalho)
FULL_BORDER_WHITE = Border(top=BORDER_STYLE_NONE, bottom=BORDER_STYLE_NONE, left=BORDER_STYLE_NONE, right=BORDER_STYLE_NONE)


ALIGNMENT_CENTER = Alignment(horizontal='center', vertical='center', wrap_text=True)


# --- Funções de Salvar e Inserir Imagens ---

def save_to_excel(data: List[Dict[str, Any]], file_path: str):
    """
    Salva uma lista de dicionários em um arquivo Excel (.xlsx) usando pandas.
    Garante a ordem das 5 colunas principais e move as colunas de suporte para o final.
    """
    if not data:
        logger.warning("Lista de dados vazia. Nenhum arquivo Excel será criado.")
        return

    try:
        df = pd.DataFrame(data)
        
        # Mapeamento e Renomeação de Colunas
        df.rename(columns={
            'Título': 'Produto',
            'Preço Numérico (R$)': 'Preço Numérico (R$)',
            'reviews': 'Número de Avaliações', 
            'rating': 'Avaliação',
            'Link da Imagem': 'Link da Imagem', 
            'Link do Produto': 'Link do Produto', 
        }, inplace=True, errors='ignore')
        
        # CORREÇÃO: REMOVER ' agora' DA COLUNA 'Preço'
        PRICE_COL_STR = 'Preço'
        if PRICE_COL_STR in df.columns:
            df[PRICE_COL_STR] = df[PRICE_COL_STR].astype(str).str.replace(' agora', '', regex=False).str.strip()
        
        # GARANTIA: Trata a coluna 'Link do Produto' para string e substitui None/NaN por ''
        LINK_COL = 'Link do Produto'
        if LINK_COL in df.columns:
            df[LINK_COL] = df[LINK_COL].astype(str).replace({'None': '', 'nan': ''})
        
        # Adiciona a coluna Imagem (nome do arquivo) - NECESSÁRIO PARA INSERIR IMAGEM
        if 'Produto' in df.columns:
            df['Imagem'] = df['Produto'].apply(
                lambda x: slugify(str(x), max_length=100, separator='_', word_boundary=True) + '.jpg' 
                if pd.notna(x) and x is not None else ''
            )

        # Seleção e Ordenação das Colunas
        MAIN_COLUMNS = [
            'Produto',             # a. Título do Anúncio
            'Preço',               # b. Valor do produto
            'Link do Produto',     # c. URL do Produto
            'Vendedor',            # d. Loja
            'Link da Imagem',      # e. URL da Imagem (URL p/ download)
        ]
        SUPPORT_COLUMNS = [
            'Imagem',              # Coluna de suporte para openpyxl.drawing
            'Preço Numérico (R$)', # Coluna de suporte para ordenação
        ]
        
        FINAL_COLUMNS = MAIN_COLUMNS + SUPPORT_COLUMNS
        
        cols_to_keep = [col for col in FINAL_COLUMNS if col in df.columns]
        final_df = df.reindex(columns=cols_to_keep)
        
        output_dir = os.path.dirname(file_path)
        if output_dir and not os.path.exists(output_dir):
            os.makedirs(output_dir)

        if 'Preço Numérico (R$)' not in final_df.columns:
             final_df['Preço Numérico (R$)'] = np.nan
        
        final_df.to_excel(file_path, index=False, engine='xlsxwriter')
        
        logger.info(f"Dados salvos com sucesso em: {file_path}. Colunas principais e de suporte salvas.")

    except Exception as e:
        logger.error(f"Erro ao salvar dados no Excel: {e}", exc_info=True)


def format_excel_and_insert_images(file_path: str, image_base_dir: Path):
    """
    APLICA TODA A FORMATAÇÃO (cores, alinhamento, bordas cinzas) E INSERE AS IMAGENS.
    Inclui o auto-ajuste de largura das colunas.
    """
    if not Path(file_path).exists():
        logger.error(f"Arquivo Excel não encontrado: {file_path}. Impossível formatar/inserir.")
        return
        
    try:
        wb = load_workbook(file_path)
        ws = wb.active
        
        header = [cell.value for cell in ws[1]]
        try:
            # Busca a coluna 'Imagem' para inserção
            image_col_index = header.index("Imagem") + 1 
        except ValueError:
            logger.warning("Coluna 'Imagem' não encontrada. Impossível inserir imagens.")
            image_col_index = -1 

        image_col_letter = get_column_letter(image_col_index) if image_col_index != -1 else None
        
        IMG_WIDTH = 120 
        IMG_HEIGHT = 120 
        
        # 1. Pré-cálculo para Auto-Ajuste de Largura
        column_widths = {}
        max_rows_to_check = 20 
        
        for row_index, row in enumerate(ws.iter_rows(max_row=max_rows_to_check), start=0):
            for col_index, cell in enumerate(row):
                value = str(cell.value) if cell.value is not None else ""
                
                # Exclui a coluna Imagem do cálculo de largura
                if image_col_index != -1 and col_index == image_col_index - 1:
                    continue

                length = len(value)
                
                current_width = column_widths.get(col_index, 0)
                if length > current_width:
                    column_widths[col_index] = length

        
        # 2. Aplica as larguras (apenas para colunas de dados)
        for col_index, max_length in column_widths.items():
            col_letter = get_column_letter(col_index + 1)
            ws.column_dimensions[col_letter].width = max_length * 1.2 + 5 

        # 3. Ajuste de Largura da Coluna de Imagem
        if image_col_letter:
            ws.column_dimensions[image_col_letter].width = IMG_WIDTH * 0.12 
        
        # 4. Iteração de Formatação por Linha
        for row_index, row in enumerate(ws.iter_rows(min_row=1, values_only=False), start=1):
            
            # --- Definição de Estilo por Linha ---
            
            # Estilo do Cabeçalho (Linha 1)
            if row_index == 1:
                fill_style = PatternFill(start_color=COLOR_HEADER_BG, end_color=COLOR_HEADER_BG, fill_type="solid")
                font_style = Font(color=COLOR_HEADER_FG, bold=True)
                border_style = FULL_BORDER_GREY_OPAQUE 
            
            # Estilo de Dados (Linhas 2 em diante)
            else:
                # Intercalação de cores (Zebra-Striping)
                fill_color = COLOR_ALT_ROW_BG if row_index % 2 == 0 else COLOR_DEFAULT_BG
                fill_style = PatternFill(start_color=fill_color, end_color=fill_color, fill_type="solid")
                font_style = Font(color="000000") # Preto
                border_style = FULL_BORDER_GREY_OPAQUE 
                
                # Inserção da Imagem (apenas se a coluna existir)
                if image_col_index != -1:
                    image_filename = ws.cell(row=row_index, column=image_col_index).value
                    if image_filename:
                        image_path = image_base_dir / image_filename
                        
                        if image_path.exists():
                            try:
                                img = OpenPyxlImage(image_path)
                                img.width = IMG_WIDTH
                                img.height = IMG_HEIGHT
                                
                                cell_anchor = f"{image_col_letter}{row_index}"
                                img.anchor = cell_anchor
                                ws.add_image(img)
                                
                                ws.row_dimensions[row_index].height = IMG_HEIGHT * 0.75 
                                
                                ws.cell(row=row_index, column=image_col_index).value = "" 
                                
                            except Exception as img_e:
                                logger.error(f"Falha ao inserir imagem em {cell_anchor}: {img_e}")

            # 5. Aplicação dos Estilos em TODAS as Células da Linha
            for cell in row:
                cell: Cell
                cell.fill = fill_style
                cell.font = font_style
                cell.alignment = ALIGNMENT_CENTER 
                cell.border = border_style
            
        wb.save(file_path)
        logger.info(f"Formatação completa e imagens aplicadas com sucesso em: {file_path}")

    except Exception as e:
        logger.error(f"Erro no processo de formatação/inserção de imagens no Excel: {e}", exc_info=True)


# --- Função de Leitura e Ordenação (Read and Sort) ---
def read_and_sort_excel(file_path: str):
    """
    Lê o arquivo Excel, ordena os produtos do mais barato para o mais caro 
    e imprime todos os resultados no console e no log, incluindo apenas as 5 colunas principais.
    """
    if not Path(file_path).exists():
        logger.error(f"Arquivo Excel não encontrado: {file_path}. Impossível ordenar.")
        return
    
    try:
        df = pd.read_excel(file_path) 

        PRICE_COL_NUMERIC = 'Preço Numérico (R$)'
        PRICE_COL_STRING = 'Preço'

        # Garante a coluna numérica para a ordenação (mesmo que ela não seja impressa no log)
        if PRICE_COL_NUMERIC not in df.columns or df[PRICE_COL_NUMERIC].isnull().all():
             logger.warning(f"Coluna numérica '{PRICE_COL_NUMERIC}' ausente. Tentando limpar '{PRICE_COL_STRING}' para ordenação.")
             df[PRICE_COL_NUMERIC] = df[PRICE_COL_STRING].astype(str).str.replace('R$', '', regex=False).str.replace('.', '', regex=False).str.replace(',', '.', regex=False).astype(float, errors='coerce')

        df_sorted = df.sort_values(by=PRICE_COL_NUMERIC, ascending=True, na_position='last')

        header = "\n--- RESULTADOS ORDENADOS (Mais Barato para o Mais Caro) ---"
        logger.info(header)
        print(header)
        
        output_lines = []
        
        # Iterar sobre todas as linhas
        for index, row in df_sorted.iterrows():
            # Obtendo APENAS as 5 colunas requeridas para a impressão
            produto = row.get('Produto', 'N/D')
            preco = row.get('Preço', 'N/D') 
            vendedor = row.get('Vendedor', 'N/D')
            link = row.get('Link do Produto', 'N/D')
            link_imagem = row.get('Link da Imagem', 'N/D') 
            
            # Garantindo a serialização de links para o console/log
            link_str = str(link) if not pd.isna(link) else 'N/D'
            link_imagem_str = str(link_imagem) if not pd.isna(link_imagem) else 'N/D'

            # Formato de Impressão
            log_console_output = (
                f"\n--- Item {index + 1} ---\n"
                f"a. Título do Produto: {produto}\n"
                f"b. Preço: {preco}\n" 
                f"c. Link do Produto: {link_str}\n"
                f"d. Loja: {vendedor}\n"
                f"e. Link da Imagem: {link_imagem_str}\n" 
            )
            
            output_lines.append(log_console_output)
            print(log_console_output)
            
        logger.info("\n" + "\n".join(output_lines))
        logger.info(f"--- Impressão de todos os {len(df_sorted)} resultados concluída. ---")

    except Exception as e:
        logger.error(f"Erro ao ler, ordenar ou imprimir o Excel: {e}", exc_info=True)