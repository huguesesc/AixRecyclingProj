"""Pure-Python Lambert-93 (EPSG:2154), GRS80 ellipsoid.

Avoids a native PROJ dependency blocked by Windows application control.
Constants: IGN Lambert conformal conic two-standard-parallel formulation.
"""
from math import sin, cos, tan, log, exp, atan, atan2, hypot, pi
E = 0.0818191910428158
N = 0.7256077650532670
C = 11754255.426096
XS = 700000.0
YS = 12655612.049876
LON0 = 3*pi/180

def forward(lon, lat):
    lon, lat = lon*pi/180, lat*pi/180
    iso = log(tan(pi/4+lat/2)*((1-E*sin(lat))/(1+E*sin(lat)))**(E/2))
    r = C*exp(-N*iso)
    return XS+r*sin(N*(lon-LON0)), YS-r*cos(N*(lon-LON0))

def inverse(x, y):
    r=hypot(x-XS, y-YS)
    lon=LON0+atan2(x-XS,YS-y)/N
    iso=-log(r/C)/N
    lat=2*atan(exp(iso))-pi/2
    for _ in range(10):
        lat=2*atan(((1+E*sin(lat))/(1-E*sin(lat)))**(E/2)*exp(iso))-pi/2
    return lon*180/pi, lat*180/pi
