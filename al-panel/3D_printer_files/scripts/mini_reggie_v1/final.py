from pic import *
J=[(dict(),(1,-.5,.34),(2000,1700),2),(dict(open_=88),(1,-.12,.24),(2000,1700),2),(dict(turf=True),(1,-.5,.34),(2000,1700),2)]
if __name__=='__main__':
    with Pool(3) as p: I=p.map(job,J)
    for x,n in zip(I,('assembled','door_open','all_turf')): x.save(f'mini_reggie_{n}_v1.png'); print(n,x.size)
