#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import os
import shutil
import logging
import json
from pathlib import Path
from datetime import datetime
from dotenv import load_dotenv  # <--- 1. Importar a biblioteca


class JsonFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        log_object = {"timestamp": datetime.fromtimestamp(record.created).isoformat(), "level": record.levelname,
                      "message": record.getMessage(), "script_path": record.pathname, "function": record.funcName,
                      "line": record.lineno}
        return json.dumps(log_object, ensure_ascii=False)


def setup_logging():
    script_dir = Path(__file__).resolve().parent
    log_dir = script_dir / 'logs'
    log_dir.mkdir(exist_ok=True)
    today_str = datetime.now().strftime("%d%m%Y")
    log_file_name = f"{today_str}.json"
    log_file = log_dir / log_file_name
    logger = logging.getLogger()
    logger.setLevel(logging.INFO)
    if logger.hasHandlers(): logger.handlers.clear()
    file_handler = logging.FileHandler(log_file, encoding='utf-8')
    file_handler.setFormatter(JsonFormatter())
    logger.addHandler(file_handler)
    stream_handler = logging.StreamHandler()
    stream_formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
    stream_handler.setFormatter(stream_formatter)
    logger.addHandler(stream_handler)


def mover_conteudo(origem_str: str, destino_str: str):
    origem_path = Path(origem_str).resolve()
    destino_path = Path(destino_str).resolve()
    if not origem_path.is_dir():
        logging.error(f"Erro: O diretório de origem '{origem_path}' não existe ou não é um diretório.");
        return
    if destino_path.is_relative_to(origem_path):
        logging.error("Erro: O diretório de destino não pode estar dentro do diretório de origem.");
        return
    try:
        destino_path.mkdir(parents=True, exist_ok=True)
    except OSError as e:
        logging.error(f"Erro ao criar o diretório de destino '{destino_path}': {e}"); return
    itens_na_origem = list(origem_path.iterdir())
    if not itens_na_origem: logging.info(f"O diretório de origem '{origem_path}' está vazio."); return
    logging.info(f"Iniciando a movimentação de {len(itens_na_origem)} item(ns)...")
    for item in itens_na_origem:
        try:
            shutil.move(str(item), str(destino_path / item.name)); logging.info(f"Movido: '{item.name}'")
        except Exception as e:
            logging.error(f"Falha ao mover '{item.name}': {e}")
    logging.info("Operação de movimentação concluída.")


def main():
    """Função principal que carrega o .env, executa a tarefa e termina."""
    # Carrega as variáveis do arquivo .env para o ambiente do sistema
    load_dotenv()

    # Lê as variáveis do ambiente
    diretorio_origem = os.getenv("CAMINHO_ORIGEM")
    diretorio_destino = os.getenv("CAMINHO_DESTINO")

    setup_logging()

    # Validação para garantir que as variáveis foram carregadas
    if not diretorio_origem or not diretorio_destino:
        logging.error(
            "ERRO CRÍTICO: As variáveis CAMINHO_ORIGEM e/ou CAMINHO_DESTINO não estão definidas no arquivo .env.")
        return  # Termina a execução

    logging.info("=" * 50)
    logging.info("Tarefa iniciada pelo agendador PM2 (configuração via .env).")
    logging.info(f"Origem: {diretorio_origem}")
    logging.info(f"Destino: {diretorio_destino}")

    mover_conteudo(diretorio_origem, diretorio_destino)

    logging.info("Tarefa finalizada com sucesso. O script será encerrado.")
    logging.info("=" * 50)


if __name__ == "__main__":
    main()