#!/usr/bin/env python3
"""Fórmula de Tipster diario. Sin dependencias.  Uso: python3 modelo/modelo.py entrada.json

entrada.json es una lista. Cada elemento, uno de estos tipos:
 {"tipo":"resultado","id":"..","seleccion":"1|X|2","casas":[[1.70,3.9,4.1],...],"cuota":1.71}
 {"tipo":"goles25","id":"..","seleccion":"mas|menos","casas":[[mas,menos],...],"cuota":1.80}
 {"tipo":"estadistica","id":"..","que":"corners|puerta|tarjetas","equipo":"total|local|visitante","linea":9.5,
  "seleccion":"mas|menos","liga":"E0","local":{"favor":5.1,"contra":4.2,"n":10},"visitante":{...},
  "casas1x2":[[..],..],"par":[cuota_mas,cuota_menos],"cuota":1.91}
 {"tipo":"jugador","id":"..","por90":0.9,"minutos90":800,"media_puesto":0.6,"minutos_previstos":70,
  "rival_concede":4.8,"media_liga":4.2,"linea":0.5,"cuota":1.80}
"casas" son cuotas completas de una misma casa y recientes; cuantas más, mejor. Las filas de comparadores con
el mejor precio de varias casas (suman menos de 101,5 %) NO valen aquí y se ignoran: solo sirven para "cuota". "cuota" es la que se puede apostar.
"""
import json,math,os,sys
A=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'parametros.json')))
PESO_MERCADO=.65   # en córners, tiros y tarjetas: 65 % cuota, 35 % modelo
VALOR_MINIMO=.02   # la cuota mínima exige un 2 % de ventaja
lg=lambda p:math.log(p/(1-p)); sg=lambda z:1/(1+math.exp(-z))
def sin_margen(c): s=sum(1/x for x in c); return [1/x/s for x in c]
def consenso(casas):
    q=[sin_margen(c) for c in casas if all(x>1 for x in c) and sum(1/x for x in c)>=1.015]
    if not q: raise ValueError('faltan cuotas completas de una misma casa')
    return [sum(x[i] for x in q)/len(q) for i in range(len(q[0]))]
def calibrar(p,k): a,b=A['mercado'][k]; return sg(a*lg(p)+b)
def resultado(casas):
    p=[calibrar(x,'resultado') for x in consenso(casas)]; s=sum(p); return [x/s for x in p]
def mas_de(linea,mu,alfa):
    """P(total > linea) con una binomial negativa de media mu."""
    r=1/max(alfa,1e-4); p=r/(r+mu); t=math.exp(r*math.log(p)); s=t
    for k in range(1,int(math.floor(linea))+1): t*=(k-1+r)/k*(1-p); s+=t
    return 1-s
def esperado(e):
    g=A['ajustes'][e['que']]; h,v=A['ligas'][e['liga']][e['que']]; m=(h+v)/2; K=g['peso_liga']
    f=lambda t,c:(min(t['n'],g['partidos'])*t[c]+K*m)/(min(t['n'],g['partidos'])+K)/m
    q=consenso(e['casas1x2']); sup=math.log(q[0]/q[2]); L,V=e['local'],e['visitante']; a,b=g['local'],g['visitante']
    ml=math.exp(a[0]*math.log(h)+a[1]*math.log(f(L,'favor'))+a[2]*math.log(f(V,'contra'))+a[3]*sup+a[4])
    mv=math.exp(b[0]*math.log(v)+b[1]*math.log(f(V,'favor'))+b[2]*math.log(f(L,'contra'))-b[3]*sup+b[4])
    return ml,mv
def calcular(e):
    x={}
    if e['tipo']=='resultado': p=resultado(e['casas'])['1X2'.index(e['seleccion'])]
    elif e['tipo']=='goles25': p=calibrar(consenso(e['casas'])[0 if e['seleccion']=='mas' else 1],'goles')
    elif e['tipo']=='estadistica':
        ml,mv=esperado(e); g=A['ajustes'][e['que']]
        mu={'total':ml+mv,'local':ml,'visitante':mv}[e['equipo']]
        pm=mas_de(e['linea'],mu,g['alfa_'+e['equipo']]); pm=pm if e['seleccion']=='mas' else 1-pm
        pk=sin_margen(e['par'])[0 if e['seleccion']=='mas' else 1]
        p=sg(PESO_MERCADO*lg(pk)+(1-PESO_MERCADO)*lg(pm)); x=dict(esperado=round(mu,2),modelo=round(pm*100,1),mercado=round(pk*100,1))
    elif e['tipo']=='jugador':   # sin histórico para comprobarlo: prudencia
        r=(e['por90']*e['minutos90']+e['media_puesto']*450)/(e['minutos90']+450)
        mu=r*e['minutos_previstos']/90*(e['rival_concede']/e['media_liga'])**.5
        pm=mas_de(e['linea'],mu,.05); pk=1/e['cuota']/1.07
        p=sg(PESO_MERCADO*lg(pk)+(1-PESO_MERCADO)*lg(pm)); x=dict(esperado=round(mu,2),modelo=round(pm*100,1),mercado=round(pk*100,1))
    else: raise ValueError('tipo desconocido')
    v=p*e['cuota']-1
    return dict(id=e['id'],confianza=round(p*100,1),necesario=round(100/e['cuota'],1),cuota=e['cuota'],minima=math.ceil((1+VALOR_MINIMO)/p*100-1e-9)/100,ventaja=round(v*100,1),compensa=v>=VALOR_MINIMO,**x)
if __name__=='__main__':
    for e in json.load(open(sys.argv[1])):
        try: print(json.dumps(calcular(e),ensure_ascii=False))
        except (ValueError,KeyError) as x: print(json.dumps(dict(id=e.get('id'),error=str(x)),ensure_ascii=False))
