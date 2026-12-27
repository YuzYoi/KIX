"""Same JR West outline for the station relief, enamel and rail pictogram."""
def jr():
    # JR West, local 01_JR_2025.pdf p.1 header. Origin at upper left,
    # in the PDF's points, rounded to .01 pt. Eight quadratic segments.
    path=[(0,9.46),(5.56,9.46),(5.56,16.11)]
    def arc(a,b,x,y):
        u,v=path[-1]
        for k in range(1,7):
            t=k/6
            s=1-t
            path.append((s*s*u+2*s*t*a+t*t*x,s*s*v+2*s*t*b+t*t*y))
    arc(5.07,18.24,11.02,18.24)
    arc(16.71,18.35,16.71,15.98)
    path.extend(((16.71,0),(38.26,0)))
    arc(43.05,.52,43.05,7.44)
    arc(43.11,14.56,38.17,14.56)
    path.extend(((36.26,14.56),(43.54,23.04),(36.16,23.04),(25.33,9.46),(36.10,9.46)))
    arc(37.60,9.35,37.60,7.31)
    arc(37.57,5.18,35.94,5.18)
    path.extend(((22.28,5.18),(22.28,17.48)))
    arc(22.49,23.45,11.02,23.45)
    arc(0,23.50,0,17.34)
    return path
