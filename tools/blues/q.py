import csv,numpy as np,librosa
N='C C# D D# E F F# G G# A A# B'.split(); nm=lambda m:N[m%12]+str(m//12-1)
P=60/193.28; D='sep/htdemucs/bbb/'
def load(f): return sorted((float(x[0]),float(x[1]),int(x[2]),int(x[3])) for x in list(csv.reader(open(f'bp/{f}_basic_pitch.csv')))[1:])
b=load('bass'); t=load('tonal')
