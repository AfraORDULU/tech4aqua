"""
Tech4Aqua - Asama 3: gunluk hava penceresi uzerinde 1D-CNN.

Her numune icin numune gununden ONCEKI W gunun (D-W .. D-1) gunluk serisi
kullanilir: yagis, en yuksek sicaklik, ortalama sicaklik (Open-Meteo / ERA5,
belediye noktasi). Numune gunu ve sonrasi kullanilmaz.

Model: iki Conv1d katmani (3 -> 16 -> 16 kanal, cekirdek 3) + global ortalama
havuzlama; cikti numunenin statik ozellikleriyle (klor, ay vb.) birlestirilip
32 noronlu katmandan gecirilir. Pencere uzunlugu W (14 veya 30) ayar
butcesinin bir parcasidir.
"""

import numpy as np
import pandas as pd
import torch
import torch.nn as nn
from sklearn.base import BaseEstimator, ClassifierMixin
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler

from src.weather import load_daily_weather

W_MAX = 30
CHANNELS = ("rain", "tmax", "tmean")


def window_columns(w_max=W_MAX):
    return [f"WIN_{c}_{k:02d}" for c in CHANNELS for k in range(w_max, 0, -1)]


def add_weather_window(df, w_max=W_MAX):
    """WIN_<kanal>_<k>: numune gununden k gun onceki deger (k = W..1)."""
    w = load_daily_weather()
    parts = []
    for town, g in w.groupby("municipality"):
        g = g.set_index("date").asfreq("D")
        f = pd.DataFrame(index=g.index)
        for c in CHANNELS:
            for k in range(w_max, 0, -1):
                f[f"WIN_{c}_{k:02d}"] = g[c].shift(k)
        f["municipality"] = town
        parts.append(f.reset_index())
    out = df.merge(pd.concat(parts), on=["municipality", "date"], how="left",
                   validate="many_to_one")
    assert len(out) == len(df)
    assert not out[window_columns(w_max)].isna().any().any()
    return out


class _Net(nn.Module):
    def __init__(self, n_static, dropout=0.2):
        super().__init__()
        self.conv = nn.Sequential(
            nn.Conv1d(len(CHANNELS), 16, 3, padding=1), nn.ReLU(),
            nn.Conv1d(16, 16, 3, padding=1), nn.ReLU(),
            nn.AdaptiveAvgPool1d(1))
        self.head = nn.Sequential(nn.Linear(16 + n_static, 32), nn.ReLU(),
                                  nn.Dropout(dropout), nn.Linear(32, 1))

    def forward(self, seq, static):
        z = self.conv(seq).squeeze(-1)
        return self.head(torch.cat([z, static], 1)).squeeze(-1)


class WeatherCNNClassifier(BaseEstimator, ClassifierMixin):
    """X: [statik ozellikler | WIN_* sutunlari (window_columns sirasiyla)]."""

    def __init__(self, n_static, window=30, epochs=80, weight_decay=1e-3,
                 lr=3e-3, batch_size=128, seed=0):
        self.n_static = n_static
        self.window = window
        self.epochs = epochs
        self.weight_decay = weight_decay
        self.lr = lr
        self.batch_size = batch_size
        self.seed = seed

    def _split(self, X):
        X = np.asarray(X, float)
        s, win = X[:, :self.n_static], X[:, self.n_static:]
        seq = win.reshape(len(X), len(CHANNELS), W_MAX)[:, :, -self.window:]
        return s, seq

    def _prep(self, X, fit=False):
        s, seq = self._split(X)
        if fit:
            self.imp_ = SimpleImputer(strategy="median",
                                      keep_empty_features=True).fit(s)
            self.sc_ = StandardScaler().fit(self.imp_.transform(s))
            self.mu_ = seq.mean(axis=(0, 2), keepdims=True)
            self.sd_ = seq.std(axis=(0, 2), keepdims=True) + 1e-6
        s = self.sc_.transform(self.imp_.transform(s))
        seq = (seq - self.mu_) / self.sd_
        return (torch.tensor(seq, dtype=torch.float32),
                torch.tensor(s, dtype=torch.float32))

    def fit(self, X, y):
        torch.manual_seed(self.seed)
        seq, s = self._prep(X, fit=True)
        y = torch.tensor(np.asarray(y, float), dtype=torch.float32)
        self.classes_ = np.array([0, 1])
        self.net_ = _Net(s.shape[1])
        pos = max(float(y.sum()), 1.0)
        lossf = nn.BCEWithLogitsLoss(
            pos_weight=torch.tensor((len(y) - pos) / pos))
        opt = torch.optim.Adam(self.net_.parameters(), lr=self.lr,
                               weight_decay=self.weight_decay)
        g = torch.Generator().manual_seed(self.seed)
        n = len(y)
        self.net_.train()
        for _ in range(self.epochs):
            perm = torch.randperm(n, generator=g)
            for i in range(0, n, self.batch_size):
                idx = perm[i:i + self.batch_size]
                opt.zero_grad()
                lossf(self.net_(seq[idx], s[idx]), y[idx]).backward()
                opt.step()
        self.net_.eval()
        return self

    def predict_proba(self, X):
        seq, s = self._prep(X)
        with torch.no_grad():
            p = torch.sigmoid(self.net_(seq, s)).numpy()
        return np.column_stack([1 - p, p])
