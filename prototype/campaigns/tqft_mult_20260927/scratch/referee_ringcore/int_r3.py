# integral self-dual rank-3 fusion rings with dims x,y >= 2:
# x^2 = 1+ax+by, xy = bx+cy, y^2 = 1+cx+ey, assoc b^2+c^2 = 1+ac+be
sols=[]
X=1500
for x in range(2,X+1):
    for c in range(0,x):
        # xy = bx + cy -> y(x-c) = bx -> b = y(x-c)/x
        # y bounded: y^2 < x^3 roughly; loop y
        ymax=int(x**1.5)+2
        for y in range(2,ymax+1):
            num=y*(x-c)
            if num % x: continue
            b=num//x
            ra=x*x-1-b*y
            if ra<0 or ra % x: continue
            a=ra//x
            re=y*y-1-c*x
            if re<0 or re % y: continue
            e=re//y
            if b*b+c*c==1+a*c+b*e:
                sols.append((x,y,a,b,c,e))
print(len(sols), sols[:20])
