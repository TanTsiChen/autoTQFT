sols=[]
for x in range(1,121):
    for y in range(1,121):
        for c in range(0,x+1):
            num=y*(x-c)
            if num<0 or num % x: continue
            b=num//x
            ra=x*x-1-b*y
            if ra<0 or ra % x: continue
            a=ra//x
            re=y*y-1-c*x
            if re<0 or re % y: continue
            e=re//y
            if b*b+c*c==1+a*c+b*e: sols.append((x,y,a,b,c,e))
print(sols)
