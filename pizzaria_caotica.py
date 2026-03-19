import threading
import queue
import timeit
import random
import time
import matplotlib.pyplot as plt

NUM_PIZZAS = 32
FILA_MAXIMA = 30

fila_pedidos = queue.Queue(maxsize=FILA_MAXIMA)
forno_semaforo = threading.Semaphore(3)
condicao_entrega = threading.Condition()

def eh_primo(n):
    if n <= 1: return False
    if n <= 3: return True
    if n % 2 == 0 or n % 3 == 0: return False
    i = 5
    while i * i <= n:
        if n % i == 0 or n % (i + 2) == 0:
            return False
        i += 6
    return True

def chef(id_chef, pizzas_por_chef):
    for _ in range(pizzas_por_chef):
        num = (10**14) + random.randint(1, 100000)
        eh_primo(num)
        
        print(f"[Chef {id_chef}] Esperando forno...")
        with forno_semaforo:
            print(f"[Chef {id_chef}] Assando pizza...")
            time.sleep(0.1)
        
        with condicao_entrega:
            fila_pedidos.put(f"premium {num}")
            condicao_entrega.notify()

def entregador(id_entregador, pizzas_por_entregador):
    for _ in range(pizzas_por_entregador):
        with condicao_entrega:
            while fila_pedidos.empty():
                condicao_entrega.wait()
            pedido = fila_pedidos.get()
            print(f"Entregue pizza {pedido} pelo Entregador {id_entregador}")

def testar_configuracao(num_chefs, num_entregadores):
    print(f"\n--- Iniciando teste: {num_chefs} Chefs | {num_entregadores} Entregadores ---")
    threads = []
    pizzas_c = NUM_PIZZAS // num_chefs
    pizzas_e = NUM_PIZZAS // num_entregadores
    
    inicio = timeit.default_timer()
    
    for i in range(num_chefs):
        t = threading.Thread(target=chef, args=(i, pizzas_c))
        threads.append(t)
        t.start()
        
    for i in range(num_entregadores):
        t = threading.Thread(target=entregador, args=(i, pizzas_e))
        threads.append(t)
        t.start()
        
    for t in threads:
        t.join()
        
    fim = timeit.default_timer()
    tempo_total = fim - inicio
    print(f"Tempo total ({num_chefs}c + {num_entregadores}e): {tempo_total:.4f} segundos")
    return tempo_total

if __name__ == "__main__":
    configs = [(1,1), (2,2), (4,4), (8,8)]
    tempos = []
    eixo_x = []
    eixo_y = []
    
    for c, e in configs:
        tempo = testar_configuracao(c, e)
        tempos.append((c+e, tempo))
        eixo_x.append(c+e)
        eixo_y.append(tempo)
        
    print("\n--- RESUMO PARA A TABELA E GRÁFICO ---")
    t1 = tempos[0][1]
    for threads_totais, t in tempos:
        speedup = t1 / t
        print(f"Threads: {threads_totais} | Tempo: {t:.4f}s | Speedup: {speedup:.4f}")

    # Gerando o gráfico automaticamente
    plt.figure(figsize=(8, 5))
    plt.plot(eixo_x, eixo_y, marker='o', linestyle='-', color='red')
    plt.title('Tempo Total x Número de Threads')
    plt.xlabel('Número total de threads (Chefs + Entregadores)')
    plt.ylabel('Tempo total (s)')
    plt.xticks(eixo_x)
    plt.grid(True, linestyle='--', alpha=0.6)
    
    nome_arquivo = 'grafico_speedup.png'
    plt.savefig(nome_arquivo)
    print(f"\n[OK] Gráfico salvo como '{nome_arquivo}' na mesma pasta.")