import wfdb
import numpy as np
import matplotlib.pyplot as plt
import re
import os

class NanoStreamECG_V2:
    def __init__(self, quantization_step=0.01):
        self.q_step = quantization_step

    def encode(self, signal):
        signal_q = np.round(signal / self.q_step).astype(int)
        deltas = np.diff(signal_q, prepend=signal_q[0])
        
        stream = []
        count_zero = 0
        
        # HEADER: Salva o valor inicial absoluto para calibração
        initial_val = signal_q[0]
        stream.append(f"I{initial_val}#") 
        
        # Começa do segundo ponto, pois o primeiro já foi definido
        deltas_real = np.diff(signal_q)
        
        for d in deltas_real:
            if d == 0:
                count_zero += 1
            else:
                if count_zero > 0:
                    if count_zero > 2:
                        stream.append(f"x{count_zero}-0v")
                    else:
                        stream.append("0v " * count_zero)
                    count_zero = 0
                sign = "+" if d > 0 else ""
                stream.append(f"{sign}{d}v")
        
        if count_zero > 0:
            stream.append(f"x{count_zero}-0v")
            
        return " ".join(stream) + "#"

    def decode(self, encoded_str, length):
        decoded_signal = []
        current_val = 0
        
        # 1. Ler Valor Inicial (I-25#)
        init_match = re.search(r"I([+\-]?\d+)#", encoded_str)
        if init_match:
            current_val = int(init_match.group(1))
            decoded_signal.append(current_val * self.q_step)
        else:
            decoded_signal.append(0) # Fallback
            
        # 2. Processar Deltas
        tokens = re.findall(r'x(\d+)-([+\-]?\d+)v|([+\-]?\d+)v', encoded_str)
        
        for t in tokens:
            if t[0]: 
                count = int(t[0])
                val = int(t[1])
                for _ in range(count):
                    current_val += val
                    decoded_signal.append(current_val * self.q_step)
            else: 
                val = int(t[2])
                current_val += val
                decoded_signal.append(current_val * self.q_step)
                
        return np.array(decoded_signal[:length])

def run_medical_benchmark():
    print("--- BAIXANDO DADOS REAIS (PhysioNet MIT-BIH) ---")
    wfdb.dl_files('mitdb', os.getcwd(), ['100.hea', '100.dat'])
    record = wfdb.rdrecord('100', sampto=1000)
    original_signal = record.p_signal[:, 0]
    
    # Usa codec V2
    codec = NanoStreamECG_V2(quantization_step=0.01)
    
    payload = codec.encode(original_signal)
    reconstructed_signal = codec.decode(payload, len(original_signal))
    
    # Cálculo de erro
    error = original_signal - reconstructed_signal
    # PRD Normalizado (Remove a média para ser justo com offset DC)
    prd = np.sqrt(np.sum(error**2) / np.sum((original_signal - np.mean(original_signal))**2)) * 100
    
    import json
    size_json = len(json.dumps(original_signal.tolist()).encode('utf-8'))
    size_asx = len(payload.encode('utf-8'))
    
    print(f"\n--- RESULTADOS DO ASXNanoStream ---")
    print(f"Compressão:            {(1 - size_asx/size_json)*100:.1f}%")
    print(f"Qualidade (PRD):       {prd:.2f}% (deve ser < 5%)")
    
    plt.figure(figsize=(12, 6))
    plt.plot(original_signal, 'b-', label='Original', alpha=0.5)
    plt.plot(reconstructed_signal, 'r--', label='Reconstruído')
    plt.legend()
    plt.title(f"Correção de Offset - PRD: {prd:.2f}%")
    plt.show()

if __name__ == "__main__":
    run_medical_benchmark()
