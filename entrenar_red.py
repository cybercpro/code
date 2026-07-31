# entrenar_red.py
# Script de entrenamiento de la Red Neuronal Profunda.
# Usa el motor_analisis_avanzado para construir features y entrenar
# la DeepTradingNet con datos históricos.

import torch
import torch.nn as nn
import torch.optim as optim
import numpy as np
import pandas as pd
import os

from motor_analisis_avanzado import NeuralAnalysisEngine
from indicadores import calcular_todos_los_indicadores
from patrones_velas import DetectorVelasPro


def preparar_dataset(csv_historico_path: str):
    """
    Lee un CSV con columnas: open, high, low, close, volume
    y construye el dataset de entrenamiento (X, y).
    """
    print(f"📥 Cargando datos históricos desde {csv_historico_path}...")
    df = pd.read_csv(csv_historico_path)
    print(f"   Velas cargadas: {len(df)}")

    # Calcular indicadores
    df = calcular_todos_los_indicadores(df)

    # Calcular features con el motor
    engine = NeuralAnalysisEngine(input_features_dim=60)
    X_list = []
    y_list = []

    # Generar etiquetas: 0=CALL, 1=PUT, 2=NEUTRAL
    # basado en el retorno de la siguiente vela
    futuros = (df['close'].shift(-1) - df['close']) / df['close']
    etiquetas = np.where(futuros > 0.0005, 0, np.where(futuros < -0.0005, 1, 2))

    print("🧠 Construyendo features vela por vela...")
    ventana = 30
    for i in range(ventana, len(df) - 1):
        try:
            df_ventana = df.iloc[i - ventana:i + 1]
            features = engine.construir_features(df_ventana)
            X_list.append(features)
            y_list.append(etiquetas[i])
        except Exception as e:
            continue

    X = np.array(X_list, dtype=np.float32)
    y = np.array(y_list, dtype=np.int64)
    print(f"   Dataset: {X.shape[0]} muestras, {X.shape[1]} features")
    print(f"   Distribución: CALL={np.sum(y==0)}, PUT={np.sum(y==1)}, NEUTRAL={np.sum(y==2)}")
    return X, y


def entrenar_modelo(csv_historico_path: str, epochs: int = 50, batch_size: int = 64,
                    lr: float = 0.001, guardar_en: str = "redes_neuronales/modelo_entrenado.pth"):
    """Entrena la red neuronal profunda con los datos históricos."""
    X, y = preparar_dataset(csv_historico_path)
    if len(X) == 0:
        print("❌ No se pudo construir el dataset")
        return

    # Modelo
    input_dim = X.shape[1]
    device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
    modelo = NeuralAnalysisEngine(input_features_dim=input_dim).modelo.to(device)
    optimizer = optim.Adam(modelo.parameters(), lr=lr, weight_decay=1e-5)
    criterion = nn.CrossEntropyLoss()
    scheduler = optim.lr_scheduler.ReduceLROnPlateau(optimizer, patience=5, factor=0.5)

    # Tensores
    X_tensor = torch.FloatTensor(X).to(device)
    y_tensor = torch.LongTensor(y).to(device)

    # Entrenamiento
    n = len(X)
    print(f"🚀 Entrenando {epochs} épocas, batch_size={batch_size}, lr={lr}")
    for epoch in range(epochs):
        modelo.train()
        permutation = torch.randperm(n)
        epoch_loss = 0.0
        correct = 0
        for i in range(0, n, batch_size):
            idx = permutation[i:i + batch_size]
            batch_x = X_tensor[idx]
            batch_y = y_tensor[idx]

            optimizer.zero_grad()
            logits, _ = modelo(batch_x)
            loss = criterion(logits, batch_y)
            loss.backward()
            optimizer.step()

            epoch_loss += loss.item() * len(batch_x)
            correct += (logits.argmax(1) == batch_y).sum().item()

        avg_loss = epoch_loss / n
        accuracy = correct / n
        scheduler.step(avg_loss)
        print(f"   Época {epoch+1:3d}/{epochs} | Loss: {avg_loss:.4f} | Acc: {accuracy:.1%}")

    # Guardar modelo
    os.makedirs(os.path.dirname(guardar_en), exist_ok=True)
    torch.save({
        'state_dict': modelo.state_dict(),
        'input_dim': input_dim,
        'accuracy': accuracy,
    }, guardar_en)
    print(f"💾 Modelo guardado en {guardar_en}")
    print(f"📊 Accuracy final: {accuracy:.1%}")


if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1:
        ruta = sys.argv[1]
    else:
        ruta = "historico.csv"
        print(f"⚠️ No se proporcionó archivo. Uso por defecto: {ruta}")
        print("   Para entrenar, ejecuta: python entrenar_red.py ruta/al/historico.csv")

    if os.path.exists(ruta):
        entrenar_modelo(ruta)
    else:
        print(f"❌ Archivo no encontrado: {ruta}")
        print("   Puedes generar uno de ejemplo con:")
        print("   python -c \"import pandas as pd; import numpy as np; \\")
        print("   n=5000; df=pd.DataFrame({'open':np.cumsum(np.random.randn(n))+100, \\")
        print("   'high':0,'low':0,'close':0,'volume':np.random.rand(n)*1000}); \\")
        print("   df['high']=df['open']+np.abs(np.random.randn(n))*0.5; \\")
        print("   df['low']=df['open']-np.abs(np.random.randn(n))*0.5; \\")
        print("   df['close']=df['open']+np.random.randn(n)*0.3; \\")
        print("   df.to_csv('historico.csv', index=False)\"")
