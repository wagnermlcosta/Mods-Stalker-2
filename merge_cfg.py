#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
merge_cfg.py

Lê dois arquivos .cfg do STALKER 2, agrupa blocos pelo SID e gera um único
arquivo .cfg consolidado com todos os parâmetros reunidos.

Uso:
    python merge_cfg.py "WeaponGeneralSetupPrototypes.cfg" "WeaponGeneralSetupPrototypes copy.cfg" "merged.cfg"

"""

import sys
import os
from collections import OrderedDict

def parse_cfg(path):
    """
    Faz parse de um arquivo .cfg e retorna um OrderedDict:
        {
            "SID": {
                "caminho.parametro": "valor",
                ...
            },
            ...
    }
    """
    resultado = OrderedDict()
    sid_atual = None
    pilha = []  # nomes de sub-structs abertas

    with open(path, "r", encoding="utf-8") as f:
        for linha_raw in f:
            linha = linha_raw.strip()

            if not linha or linha.startswith("//"):
                continue

            if linha == "struct.end":
                if pilha:
                    pilha.pop()
                else:
                    sid_atual = None
                continue

            if sid_atual is not None and "struct.begin" in linha:
                # Sub-struct dentro do SID atual (ex: RecoilParams, AimingEffects)
                nome_sub = linha.split(":")[0].strip()
                pilha.append(nome_sub)
                continue

            if "struct.begin" in linha:
                # Novo SID raiz (apenas quando estamos fora de qualquer bloco)
                partes = linha.split(":", 1)
                sid = partes[0].strip()
                if "struct.begin" in partes[1]:
                    sid_atual = sid
                    pilha = []
                    if sid_atual not in resultado:
                        resultado[sid_atual] = OrderedDict()
                continue

            if "=" in linha and sid_atual is not None:
                chave, valor = linha.split("=", 1)
                chave = chave.strip()
                valor = valor.strip()

                if pilha:
                    caminho_completo = ".".join(pilha + [chave])
                else:
                    caminho_completo = chave

                params = resultado[sid_atual]
                if caminho_completo in params:
                    existente = params[caminho_completo]
                    if isinstance(existente, list):
                        existente.append(valor)
                    else:
                        params[caminho_completo] = [existente, valor]
                else:
                    params[caminho_completo] = valor
                continue

            if ": struct.begin" in linha and sid_atual is not None:
                nome_sub = linha.split(":")[0].strip()
                pilha.append(nome_sub)
                continue

    return resultado


def merge_params(params1, params2):
    """
    Mescla dois dicionários de parâmetros de um mesmo SID.
    Se a mesma chave tiver valores diferentes, prioriza params2 e registra conflito.
    Retorna (mesclado, conflitos).
    """
    mesclado = OrderedDict()
    conflitos = []

    todas_chaves = list(params1.keys()) + [k for k in params2.keys() if k not in params1]

    for chave in todas_chaves:
        v1 = params1.get(chave)
        v2 = params2.get(chave)

        if v1 is not None and v2 is not None:
            if v1 == v2:
                mesclado[chave] = v1
            else:
                mesclado[chave] = v2
                conflitos.append((chave, v1, v2))
        elif v2 is not None:
            mesclado[chave] = v2
        else:
            mesclado[chave] = v1

    return mesclado, conflitos


def reconstruir_bloco(sid, params):
    """
    Reconstrói o texto de um bloco .cfg a partir de chaves pontilhadas.
    Exemplo de chave: "RecoilParams.RecoilRadius" => sub-struct RecoilParams.
    """
    linhas = []
    linhas.append(f"{sid} : struct.begin {{bpatch}}")

    entradas = []
    for chave, valor in params.items():
        partes = chave.split(".")
        nome_final = partes[-1]
        substructs = partes[:-1]
        entradas.append((substructs, nome_final, valor))

    # Mantém a ordem de inserção: primeiro parâmetros do arquivo 1,
    # depois parâmetros novos do arquivo 2.

    def emitir(entradas_filtradas, nivel):
        i = 0
        while i < len(entradas_filtradas):
            substructs, chave_final, valor = entradas_filtradas[i]

            if not substructs:
                espaco = "   " * nivel
                if isinstance(valor, list):
                    for v in valor:
                        linhas.append(f"{espaco}{chave_final} = {v}")
                else:
                    linhas.append(f"{espaco}{chave_final} = {valor}")
                i += 1
            else:
                nome_sub = substructs[0]
                grupo = []
                while i < len(entradas_filtradas) and entradas_filtradas[i][0] and entradas_filtradas[i][0][0] == nome_sub:
                    s, c, v = entradas_filtradas[i]
                    grupo.append((s[1:], c, v))
                    i += 1

                espaco = "   " * nivel
                linhas.append(f"{espaco}{nome_sub} : struct.begin {{bpatch}}")
                emitir(grupo, nivel + 1)
                linhas.append(f"{espaco}struct.end")

    emitir(entradas, 1)

    linhas.append("struct.end")
    return "\n".join(linhas)


def gerar_saida(dados_mergeados, caminho_saida):
    """
    Escreve o arquivo .cfg consolidado.
    """
    with open(caminho_saida, "w", encoding="utf-8") as f:
        primeiro = True
        for sid in dados_mergeados:
            if not primeiro:
                f.write("\n")
            primeiro = False
            bloco = reconstruir_bloco(sid, dados_mergeados[sid])
            f.write(bloco + "\n")


def main():
    if len(sys.argv) < 3:
        print("Uso: python merge_cfg.py arquivo1.cfg arquivo2.cfg [saida.cfg]")
        sys.exit(1)

    arq1 = sys.argv[1]
    arq2 = sys.argv[2]
    saida = sys.argv[3] if len(sys.argv) > 3 else "WeaponGeneralSetupPrototypes_Merged.cfg"

    if not os.path.isfile(arq1):
        print(f"Erro: arquivo não encontrado: {arq1}")
        sys.exit(1)
    if not os.path.isfile(arq2):
        print(f"Erro: arquivo não encontrado: {arq2}")
        sys.exit(1)

    print(f"Lendo arquivo 1: {arq1}")
    dados1 = parse_cfg(arq1)
    print(f"  -> {len(dados1)} SID(s) encontrado(s)")

    print(f"Lendo arquivo 2: {arq2}")
    dados2 = parse_cfg(arq2)
    print(f"  -> {len(dados2)} SID(s) encontrado(s)")

    sids1 = set(dados1.keys())
    sids2 = set(dados2.keys())
    sids_comuns = sids1 & sids2
    sids_apenas1 = sids1 - sids2
    sids_apenas2 = sids2 - sids1

    print(f"\nSIDs apenas no arquivo 1: {len(sids_apenas1)}")
    for s in sorted(sids_apenas1):
        print(f"  - {s}")
    print(f"SIDs apenas no arquivo 2: {len(sids_apenas2)}")
    for s in sorted(sids_apenas2):
        print(f"  - {s}")
    print(f"SIDs comuns: {len(sids_comuns)}")

    dados_finais = OrderedDict()
    total_conflitos = 0

    for sid in sorted(sids_apenas1):
        dados_finais[sid] = dados1[sid]

    for sid in sorted(sids_apenas2):
        dados_finais[sid] = dados2[sid]

    for sid in sorted(sids_comuns):
        mesclado, conflitos = merge_params(dados1[sid], dados2[sid])
        dados_finais[sid] = mesclado
        total_conflitos += len(conflitos)
        if conflitos:
            print(f"\nConflitos em {sid}:")
            for chave, v1, v2 in conflitos:
                print(f"  {chave}: arq1='{v1}' vs arq2='{v2}' -> mantido '{v2}'")

    gerar_saida(dados_finais, saida)

    print(f"\n=== RESUMO ===")
    print(f"Total de SIDs únicos: {len(dados_finais)}")
    print(f"Total de conflitos resolvidos (priorizou arq2): {total_conflitos}")
    print(f"Arquivo de saída gerado: {os.path.abspath(saida)}")


if __name__ == "__main__":
    main()