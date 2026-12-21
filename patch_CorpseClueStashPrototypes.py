# Script em Python para processar um arquivo .cfg
# Regras:
# - Para cada node (struct.begin ... struct.end) de NÍVEL SUPERIOR:
# - Remover todos os parâmetros existentes
# - Manter BaseSpawnChance = 0.5, 1.0, 0.25, 0.0 (o usuário escolhe no momento que for usar)
# - Manter AddSpawnChance = 0.0
# - Se não existir, inserir
# - Garantir que struct.begin contenha a chave {bpatch}
# - Remover todo conteúdo fora dos nodes (structs de nível superior)
# - PRESERVAR indentação original

import re

INPUT_FILE = "CorpseClueStashPrototypes.cfg"
OUTPUT_FILE = "CorpseClueStashPrototypes1.cfg"

MARKER_KEY = "BaseSpawnChance = 0.5"
MARKER_KEY_2 = "AddSpawnChance = 0.0"

with open(INPUT_FILE, "r", encoding="utf-8") as f:
    lines = f.readlines()

output = []
nesting_level = 0  # Contador de níveis de aninhamento
inside_top_level_struct = False  # Flag para saber se estamos dentro de um struct de nível superior
top_level_indent = ""
struct_end_indent = ""
param_indent = ""

for line in lines:
    stripped = line.strip()

    # Detecta início do node
    if "struct.begin" in stripped:
        nesting_level += 1

        if nesting_level == 1:  # Apenas structs de nível superior
            inside_top_level_struct = True
            # Extrai índice do node (ex: [0] : struct.begin)
            prefix = line.split("struct.begin")[0]
            node_header = f"{prefix}struct.begin {{bpatch}}\n"
            output.append(node_header)
            top_level_indent = prefix
            struct_end_indent = prefix[: len(prefix) - len(prefix.lstrip())]
            param_indent = ""
            continue
        # Para structs aninhadas, não adiciona nada (remove completamente)
        continue

    # Detecta fim do node
    if stripped == "struct.end":
        nesting_level -= 1

        if nesting_level == 0:  # Fim de struct de nível superior
            marker_indent = param_indent or f"{top_level_indent}\t"
            output.append(f"{marker_indent}{MARKER_KEY}\n")
            output.append(f"{marker_indent}{MARKER_KEY_2}\n")
            output.append(f"{struct_end_indent}struct.end\n")
            inside_top_level_struct = False
            continue
        # Para structs aninhadas, não adiciona nada (remove completamente)
        continue

    # Dentro de structs de nível superior, ignora todos os parâmetros
    if nesting_level > 0:
        if nesting_level == 1 and not param_indent and stripped and stripped != "struct.end":
            param_indent = line[: len(line) - len(line.lstrip())]
        continue

    # Linhas fora de nodes são IGNORADAS (removidas)
    # Não adicionamos nada ao output para conteúdo fora de structs

with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
    f.writelines(output)

print("Arquivo processado com sucesso!")
print(f"Saída gerada em: {OUTPUT_FILE}")