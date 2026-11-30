import numpy as np
import math; 
from itertools import combinations,permutations
  

  

#-----FUNZIONE POWERSET-----
def powerset(A):
	if A == []:
		yield []
	else:
		a = A[0]
		for tail in powerset(A[1:]):
			yield tail
			yield [a] + tail
			



#-----FUNZIONE COVER-----
def computeBeta(V,verbose=0):
	I=np.sqrt(V[0]**2+V[2]**2) 
	#if verbose:
		#print('I:' +str(I))
	if I==0: 
		return [0] 
		
	if V[2]==0: 
		return [0,np.pi] 
		
	if V[0]==0: 
		return [np.pi/2,-np.pi/2] 
		
	beta=np.arcsin(np.abs(V[2]/I)) 
	#if verbose:
		#print('beta:' +str(beta))
	if V[0]* V[2] > 0: 
		#if verbose:
			#print('betas:' +str([beta,-np.pi+beta]))
		return [beta,-np.pi+beta] 
		
		
	if V[0]* V[2] < 0: 
		#if verbose:
			#print('betas:' +str([-beta,np.pi-beta]))
		return [-beta,np.pi-beta] 
		

def cover (P,F,verbose=0): 
	V=F[0] 
	T=F[1] 
	beta=computeBeta(V,verbose)
	res=[] 
	for b in beta: 
		found=0
		for itl in range(len(P['betamin'])):
			if b>=P['betamin'][itl] and b<=P['betamax'][itl]:
				found=1
		if (found==1):
		
			rot=np.array([[np.cos(b),0,np.sin(b)],[0,1,0],[-np.sin(b),0,np.cos(b)]]) 
			rT=np.matmul(rot,T) 
			if(rT[0]>=P['txmin']) and (rT[0]<=P['txmax']) and (rT[2]>=P['tzmin']) and (rT[2]<=P['tzmax']): 
				rV=np.matmul(rot,V+T)-rT 
				I=np.sqrt(rV[0]**2+rV[1]**2) 
				
				
				alpha=np.arcsin(np.abs(rV[0]/I)) 

				if rV[0]>=0 and rV[1]>=0: 
					alpha=-np.pi+alpha
				if rV[0]>=0 and rV[1]<0: 
					alpha=-alpha
				if rV[0]<0 and rV[1]>=0: 
					alpha=np.pi-alpha
				found=0
				for itl in range(len(P['alphamin'])):
					if(-alpha>=P['alphamin'][itl]) and (-alpha<=P['alphamax'][itl]):
						found=1
				if (found==1):
				
					res.append([-alpha,-rT[2],-rT[0],b]) 
	#if verbose:
		#print('res:' +str(res))
	return res

#-----FUNZIONE DIST-----
def dist(P,c_s,c_t,verbose=0,):
	metric = P.get("metric", "Linf")
	
	found_s=0
	for j in range(len(P['alphamin'])):
		if c_s[0]>=P['alphamin'][j] and c_s[0]<=P['alphamax'][j]:
			found_s=1
	found_t=0
	for j in range(len(P['alphamin'])):
		if c_t[0]>=P['alphamin'][j] and c_t[0]<=P['alphamax'][j]:
			found_t=1

	
	if  (found_s==1) and  (found_t==1):
		teta1=-2
		for i in range(len(P['alphamin'])):
			
			if P['alphamin'][i]==-np.pi and  P['alphamax'][i]==np.pi:		  
				
				teta1=min(((max(c_s[0],c_t[0]))-(min(c_s[0],c_t[0]))),2*np.pi-((max(c_s[0],c_t[0]))-(min(c_s[0],c_t[0]))))
				
				break 
					
			
			elif (max(c_s[0],c_t[0]))<=P['alphamax'][i] and (min(c_s[0],c_t[0]))>=P['alphamin'][i]:
			
				teta1=((max(c_s[0],c_t[0]))-(min(c_s[0],c_t[0])))
				
				break
				
				
			elif (max(c_s[0],c_t[0]))>=P['alphamin'][i] and (min(c_s[0],c_t[0]))<P['alphamin'][i] and (len(P['alphamin']))==2:
				if P['alphamax'][i]==np.pi and P['alphamin'][1-i]==-np.pi:
			
					teta1=2*np.pi-((max(c_s[0],c_t[0]))-(min(c_s[0],c_t[0])))
					
					break 
				
		if teta1<0:
			return teta1 
				
		   
		time_anello=(np.abs((teta1)/(P['omegalpha'])))
		

	else:
		return -1   
					
	
	
	found_1=0
	for j in range(len(P['betamin'])):
		if c_s[3]>=P['betamin'][j] and c_s[3]<=P['betamax'][j]:
			found_1=1
	found_2=0
	for j in range(len(P['betamin'])):
		if c_t[3]>=P['betamin'][j] and c_t[3]<=P['betamax'][j]:
			found_2=1

	
	if  (found_1==1) and  (found_2==1):
		teta2=-4
		for i in range(len(P['betamin'])):
			
			if P['betamin'][i]==-np.pi and  P['betamax'][i]==np.pi: 
				teta2=min(((max(c_s[3],c_t[3]))-(min(c_s[3],c_t[3]))),2*np.pi-((max(c_s[3],c_t[3]))-(min(c_s[3],c_t[3]))))
				
				break
				
			
			elif (max(c_s[3],c_t[3]))<=P['betamax'][i] and (min(c_s[3],c_t[3]))>=P['betamin'][i]:
			
				teta2=((max(c_s[3],c_t[3]))-(min(c_s[3],c_t[3])))
				
				break
				
				
			elif (max(c_s[3],c_t[3]))>=P['betamin'][i] and (min(c_s[3],c_t[3]))<P['betamin'][i] and len(P['betamin'])==2:
				if P['betamax'][i]==np.pi and P['betamin'][1-i]==-np.pi:  
				 
				
				
					teta2=2*np.pi-((max(c_s[3],c_t[3]))-(min(c_s[3],c_t[3])))
					
					break
				
				
		if teta2<0:
			return teta2 
						 
		   
		time_rotlettino=(np.abs((teta2)/(P['omegabeta'])))
		
	else:
		return -3  
				   
	
	
	
	if(c_s[1]>=P['tzmin']) and (c_s[1]<=P['tzmax']) and (c_t[1]>=P['tzmin']) and (c_t[1]<=P['tzmax']):
		deltasz=max(c_s[1],c_t[1])-min(c_s[1],c_t[1])
		
		time_trsZlettino=(np.abs(deltasz/P['v_z']))
		
		
	else:
		return -5 

	
	
	if(c_s[2]>=P['txmin']) and (c_s[2]<=P['txmax']) and (c_t[2]>=P['txmin']) and (c_t[2]<=P['txmax']):
		deltasx=max(c_s[2],c_t[2])-min(c_s[2],c_t[2])
		
		time_trsXlettino=(np.abs(deltasx/P['v_x']))
		
		
	else:
		return -6 
	
	tt=[time_anello,time_rotlettino,time_trsZlettino,time_trsXlettino]
	

	if metric == "Linf":
		time = np.max(tt)
	elif metric == "L1":
		time = np.sum(tt)
	else:
		raise ValueError(f"Unsupported metric: {metric}")

	return time

def getSysParameters():
	PSF1={}
	PSF1['betamin']=[-np.pi]
	PSF1['betamax']=[np.pi]
	PSF1['txmin']=-1 #metri
	PSF1['txmax']=1  #metri
	PSF1['tzmin']=-1.5 #metri
	PSF1['tzmax']=1.5  #metri
	PSF1['alphamin']=[-np.pi]
	PSF1['alphamax']=[np.pi]
	PSF1['omegalpha']=0.105 #rad al secondo
	PSF1['omegabeta']=0.209 #rad al secondo
	PSF1['v_x']=0.06 #metri al secondo
	PSF1['v_z']=0.06

	PSF2={}
	PSF2['betamin']=[-np.pi]
	PSF2['betamax']=[np.pi]
	PSF2['txmin']=-1 #metri
	PSF2['txmax']=1  #metri
	PSF2['tzmin']=-1.5 #metri
	PSF2['tzmax']=1.5  #metri
	PSF2['alphamin']=[-np.pi/2]
	PSF2['alphamax']=[np.pi]
	PSF2['omegalpha']=0.105 #rad al secondo
	PSF2['omegabeta']=0.209 #rad al secondo
	PSF2['v_x']=0.06 #metri al secondo
	PSF2['v_z']=0.06

	PSF3={}
	PSF3['betamin']=[-np.pi]
	PSF3['betamax']=[np.pi]
	PSF3['txmin']=-1 #metri
	PSF3['txmax']=1  #metri
	PSF3['tzmin']=-1.5 #metri
	PSF3['tzmax']=1.5  #metri
	PSF3['alphamin']=[0]
	PSF3['alphamax']=[np.pi]
	PSF3['omegalpha']=0.105 #rad al secondo
	PSF3['omegabeta']=0.209 #rad al secondo
	PSF3['v_x']=0.06 #metri al secondo
	PSF3['v_z']=0.06

	P={'1':PSF1,'2':PSF2,'3':PSF3}
	return P

