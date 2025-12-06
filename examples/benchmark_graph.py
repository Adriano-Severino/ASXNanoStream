import json
import matplotlib.pyplot as plt
import numpy as np

# --- ASXNanoStream Protocol (NSP) ---
class NanoStreamEncoder:
    def encode_frame(self, pixels, width):
        """Converte uma matriz de pixels (0/1) para NanoStream"""
        stream = []
        count = 0
        last_val = None
        
        for val in pixels:
            if val == last_val:
                count += 1
            else:
                if last_val is not None:
                    cmd = "1b" if last_val == 1 else "0b"
                    if count > 2: 
                        stream.append(f"x{count}-{cmd}")
                    else:
                        stream.extend([cmd] * count)
                last_val = val
                count = 1
        
        # Último bloco
        cmd = "1b" if last_val == 1 else "0b"
        if count > 2:
            stream.append(f"x{count}-{cmd}")
        else:
            stream.extend([cmd] * count)
            
        return "".join(stream) + "z"

# --- SIMULAÇÃO DE DADOS REAIS ---
# Cenário: Frame de Painel de LED 32x32 (1024 pixels) com uma linha desenhada
pixels = [0] * 1024 
start, end = 500, 524
for i in range(start, end):
    pixels[i] = 1

# 1. Método Padrão (JSON)
json_payload = json.dumps({"frame": 1, "pixels": pixels})
size_json = len(json_payload.encode('utf-8'))

# 2. Meu Método (ASXNanoStream)
encoder = NanoStreamEncoder()
ns_payload = encoder.encode_frame(pixels, 32)
size_ns = len(ns_payload.encode('utf-8'))

# Cálculos de Custo
cost_sat_per_kb = 0.01 # $0.01 por Kilobyte (Satélite Iridium/Globalstar)
cost_json = (size_json / 1000) * cost_sat_per_kb
cost_ns = (size_ns / 1000) * cost_sat_per_kb
economy_pct = (1 - (size_ns / size_json)) * 100

# --- GERAÇÃO DOS GRÁFICOS ---
def plot_benchmark():
    # Configurações visuais
    plt.style.use('ggplot')
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6))
    
    # Gráfico 1: Comparação de Bytes (Escala Logarítmica para visualizar a diferença brutal)
    labels = ['JSON (Standard)', 'ASXNanoStream']
    values = [size_json, size_ns]
    colors = ['#ff9999', '#66b3ff']
    
    bars = ax1.bar(labels, values, color=colors)
    ax1.set_ylabel('Payload Size (Bytes)')
    ax1.set_title(f'Redução de Dados: {size_json}B -> {size_ns}B')
    
    # Colocar valores em cima das barras
    for bar in bars:
        height = bar.get_height()
        ax1.text(bar.get_x() + bar.get_width()/2., height,
                 f'{height} bytes', ha='center', va='bottom', fontweight='bold')

    # Gráfico 2: Pizza de Economia
    ax2.pie([size_ns, size_json - size_ns], labels=['Payload (Seu)', 'Lixo Removido'], 
            colors=['#66b3ff', '#ffcc99'], autopct='%1.1f%%', startangle=140, explode=(0.1, 0))
    ax2.set_title(f'Economia de Banda: {economy_pct:.1f}%')

    # Títulos e Exibição
    plt.suptitle('Benchmark: ASXNanoStream Protocol vs Indústria (IoT/Satélite)', fontsize=16)
    plt.tight_layout()
    
    print(f"--- RESULTADOS ---")
    print(f"JSON Size: {size_json} bytes")
    print(f"ASX Protocol: {size_ns} bytes")
    print(f"Economia: {economy_pct:.2f}%")
    print(f"Custo JSON (10k msgs): ${cost_json * 10000:.2f}")
    print(f"Custo ASX (10k msgs):  ${cost_ns * 10000:.2f}")
    
    plt.show()

if __name__ == "__main__":
    plot_benchmark()