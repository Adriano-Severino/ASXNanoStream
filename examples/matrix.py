import matplotlib.pyplot as plt
import numpy as np
import json


def simulate_led_matrix_final():
    # --- CENÁRIO: Painel de 32x32 pixels ---
    width, height = 32, 32
    total_pixels = width * height
    
    # Criando um frame "esparso" (Típico de letreiros)
    pixels = np.zeros(total_pixels, dtype=int)
    
    # Acende a linha do meio (linha 16)
    start = 16 * width
    end = start + width
    pixels[start:end] = 1 
    
    # --- CÁLCULO DE PAYLOAD ---
    payload_json = json.dumps({"frame": 1, "data": pixels.tolist()})
    size_json = len(payload_json.encode('utf-8'))
    
    # Lógica: 512 zeros -> 32 uns -> 480 zeros
    payload_asx = f"x{start}-0bx{width}-1bx{total_pixels - end}-0bz"
    size_asx = len(payload_asx.encode('utf-8'))
    
    economy = (1 - size_asx/size_json) * 100
    
    # --- LOGS ---
    print(f"--- BENCHMARK DISPLAY LED ---")
    print(f"JSON Size: {size_json} bytes")
    print(f"ASX Size:  {size_asx} bytes")
    print(f"Economia:  {economy:.2f}%")
    
    matrix = pixels.reshape((height, width))

    # --- IMAGEM 1: led_matrix_proof.png (FUNDO PRETO, LINHA BRANCA) ---
    fig, ax = plt.subplots(figsize=(6, 6), facecolor='black')
    ax.set_facecolor('black')
    
    # cmap='gray' com fundo preto: 0=preto, 1=branco
    im = ax.imshow(matrix, cmap='gray', vmin=0, vmax=1, 
                   interpolation='nearest', aspect='equal')
    
    ax.set_title(f"Frame de LED 32x32\nJSON: {size_json}B vs ASX: {size_asx}B", 
                 fontsize=14, color='white')
    
    # Grade VISÍVEL
    ax.set_xticks(np.arange(0, width, 4))
    ax.set_yticks(np.arange(0, height, 4))
    ax.grid(color='gray', linestyle='-', linewidth=0.8, alpha=0.5)
    
    # Remove os números dos eixos
    ax.set_xticklabels([])
    ax.set_yticklabels([])
    ax.tick_params(colors='white')
    
    plt.savefig('led_matrix_proof.png', bbox_inches='tight', dpi=150, facecolor='black')
    plt.close()
    print("Salvo: led_matrix_proof.png (Fundo PRETO, Linha BRANCA)")

    # --- IMAGEM 2: led_matrix_neon.png (Versão Marketing) ---
    fig = plt.figure(figsize=(8, 8), facecolor='#202020')
    
    # Efeito Neon
    plt.imshow(matrix, cmap='hot', vmin=0, vmax=1.2, interpolation='nearest')
    
    # Textos Coloridos
    plt.text(width/2 - 0.5, -2, f"JSON: {size_json} Bytes", color='#ff6b6b', 
             fontsize=16, ha='center', fontweight='bold')
    plt.text(width/2 - 0.5, height + 3, f"ASX: {size_asx} Bytes (99% less)", color='#4ecdc4', 
             fontsize=16, ha='center', fontweight='bold')
             
    plt.title("Simulação: Painel de LED 32x32", color='white', fontsize=18, pad=20)
    plt.axis('off')
    
    plt.savefig('led_matrix_neon.png', facecolor='#202020', edgecolor='none', dpi=150, bbox_inches='tight')
    plt.close()
    print("Salvo: led_matrix_neon.png (Versão Neon)")


if __name__ == "__main__":
    simulate_led_matrix_final()
