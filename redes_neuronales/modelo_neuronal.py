# redes_neuronales/modelo_neuronal.py
# Red Neuronal Profunda (Deep Neural Network) para predicción de dirección
# Arquitectura inspirada en la teoría de los manuales:
#   - Múltiples capas densas con BatchNorm y Dropout (anti-overfitting)
#   - Activaciones no lineales (ReLU, GELU)
#   - Cabeza de salida: 3 clases (CALL, PUT, NEUTRAL) con softmax
#   - Cabeza de confianza: neurona sigmoide adicional
#
# Pensada para trabajar con ~50 features de entrada (patrones + indicadores + multi-timeframe)

import torch
import torch.nn as nn
import torch.nn.functional as F


class DeepTradingNet(nn.Module):
    """
    Red neuronal profunda multi-capa con:
        * 5 capas densas con normalización y dropout
        * Activación GELU (más estable que ReLU en redes profundas)
        * Cabezas separadas: clasificación (3 clases) + confianza
    """

    def __init__(self, input_dim: int, hidden_dims=(256, 128, 64, 32, 16), dropout_rate=0.30):
        """
        :param input_dim: número de features de entrada (≈ 50)
        :param hidden_dims: tupla con tamaños de las capas ocultas
        :param dropout_rate: tasa de dropout (0.30 es robusto)
        """
        super(DeepTradingNet, self).__init__()

        layers = []
        prev_dim = input_dim
        for h_dim in hidden_dims:
            layers.append(nn.Linear(prev_dim, h_dim))
            layers.append(nn.BatchNorm1d(h_dim))
            layers.append(nn.GELU())
            layers.append(nn.Dropout(dropout_rate))
            prev_dim = h_dim

        self.trunk = nn.Sequential(*layers)

        # Cabeza de clasificación: 3 clases (CALL=0, PUT=1, NEUTRAL=2)
        self.clasificacion = nn.Sequential(
            nn.Linear(prev_dim, 16),
            nn.GELU(),
            nn.Dropout(dropout_rate / 2),
            nn.Linear(16, 3),
        )

        # Cabeza de confianza: probabilidad de que la predicción sea correcta
        self.confianza = nn.Sequential(
            nn.Linear(prev_dim, 8),
            nn.GELU(),
            nn.Linear(8, 1),
        )

        # Inicialización Kaiming (mejor para GELU)
        self._init_weights()

    def _init_weights(self):
        for m in self.modules():
            if isinstance(m, nn.Linear):
                nn.init.kaiming_normal_(m.weight, nonlinearity='relu')
                if m.bias is not None:
                    nn.init.zeros_(m.bias)

    def forward(self, x):
        """
        :param x: tensor de forma (batch, input_dim)
        :return: logits (batch, 3), confianza (batch, 1) entre 0 y 1
        """
        features = self.trunk(x)
        logits = self.clasificacion(features)
        confianza = torch.sigmoid(self.confianza(features))
        return logits, confianza


class DeepTradingLSTM(nn.Module):
    """
    Red LSTM secundaria para capturar dependencias temporales
    (usa ventanas de las últimas N velas).
    """

    def __init__(self, input_dim: int, sequence_length: int = 30, hidden_size: int = 64, num_layers: int = 2, dropout=0.2):
        super(DeepTradingLSTM, self).__init__()
        self.lstm = nn.LSTM(
            input_size=input_dim,
            hidden_size=hidden_size,
            num_layers=num_layers,
            batch_first=True,
            dropout=dropout,
        )
        self.fc = nn.Sequential(
            nn.Linear(hidden_size, 32),
            nn.GELU(),
            nn.Dropout(dropout),
            nn.Linear(32, 3),
        )

    def forward(self, x):
        # x: (batch, seq_len, features)
        lstm_out, _ = self.lstm(x)
        last = lstm_out[:, -1, :]  # última salida
        return self.fc(last)


class ModeloHibrido(nn.Module):
    """
    Modelo híbrido: combina la DNN principal con la LSTM.
    Más lento de entrenar pero mucho más preciso.
    """

    def __init__(self, input_dim: int, sequence_length: int = 30, dnn_dims=(256, 128, 64)):
        super(ModeloHibrido, self).__init__()
        self.dnn = DeepTradingNet(input_dim=input_dim, hidden_dims=dnn_dims)
        self.lstm = DeepTradingLSTM(input_dim=input_dim, sequence_length=sequence_length)
        # Combinar: DNN (3) + LSTM (3) = 6 features → clasificador final
        self.combinador = nn.Sequential(
            nn.Linear(6, 16),
            nn.GELU(),
            nn.Dropout(0.2),
            nn.Linear(16, 3),
        )

    def forward(self, x_flat, x_seq):
        dnn_logits, dnn_conf = self.dnn(x_flat)
        lstm_logits = self.lstm(x_seq)
        combined = torch.cat([dnn_logits, lstm_logits], dim=1)
        final = self.combinador(combined)
        return final, dnn_conf
