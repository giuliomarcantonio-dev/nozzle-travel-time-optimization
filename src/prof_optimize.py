import json
import os
import time

import numpy as np
import networkx as nx

from PTDPUtils import cover, dist

def optimize (P,fields,boost,metric='Linf',scale=10):
    #P:parameters
    #fields:fields information
    #metric: 'Linf' or 'L1'
    #scale: scale factor
    #Configurations
    D={}
    Dlist=[]
    #Default Configuration
    D[(0,1)]=[0,0,0,0]
    Dlist.append([1])	
    i=1
    ii=2
    #For each input field F
    for field in fields:
        #c contains the configurations covering F
        c=cover(P,field) 
        if len(c)==0: 
            return ('There are no configurations covering the field '+str(field), field)
        else:
            f_list=[]
            i2=1
            #For each configuration C in c
            for c1 in c:
                #add C to D
                D[(i,i2)]=c1  			 
                i2=i2+1
                f_list.append(ii)
                ii=ii+1
            Dlist.append(f_list)
        i=i+1 
    with open("log2.txt",'a+',encoding = 'utf-8') as fl:
        fl.write('Configurations:\n')
        fl.write(str(D)+'\n')
    #List of E-GTSP graph vertices
    GTSP_vertices=[]
    #E-GTSP distance matrix
    GTSP_distances=np.zeros((len(D),len(D)))
    #ATSP distance matrix
    ATSP_distances=np.zeros((len(D),len(D)))
    #Maximum distance between configurations
    GTSP_M=0
    for conf1 in D:
        for conf2 in D:
            GTSP_M=np.max([GTSP_M,dist(P,D[conf1],D[conf2],metric=metric)])
    GTSP_M=GTSP_M*len(D)
    
    GTSP_i=0
    for conf1 in D:
        GTSP_j=0 
        GTSP_vertices.append(conf1)
        for conf2 in D:
            GTSP_distances[GTSP_i,GTSP_j]=dist(P,D[conf1],D[conf2],metric=metric)
            #GTSP-ATSP conversion (distance matrix)
            #conf1 and conf2 in the same cluster
            if(conf1[0]==conf2[0]):
                #set the tour 0->1->2->3...->n-1->n in the cluster to cost 0
                #if ((conf2[1]==conf1[1]+1) or (conf2[1]==conf1[1]) or (conf2[1]==1 and not ((conf1[0],conf1[1]+1) in D))): self loop non a 0
                if ((conf2[1]==conf1[1]+1) or (conf2[1]==1 and not ((conf1[0],conf1[1]+1) in D))):
                    ATSP_distances[GTSP_i,GTSP_j]=0
                #other distances set to the double of GTSP_M
                else:
                    ATSP_distances[GTSP_i,GTSP_j]=2*GTSP_M
            #conf1 and conf2 in different cluster
            else:
                #conf3 is the configuration following conf1 in the tour
                if (conf1[0],conf1[1]+1) in D:
                    conf3=(conf1[0],conf1[1]+1)
                else:
                    conf3=(conf1[0],1)
                ATSP_distances[GTSP_i,GTSP_j]=GTSP_M+dist(P,D[conf3],D[conf2],metric=metric)
            GTSP_j=GTSP_j+1
        GTSP_i=GTSP_i+1
    #GTSP/ATSP Graphs
    GTSP_grph=[GTSP_vertices,GTSP_distances]
    ATSP_grph=[GTSP_vertices,ATSP_distances]
    with open("log2.txt",'a+',encoding = 'utf-8') as fl:
        fl.write('Distances (ptdp):\n')
        fl.write(str(GTSP_distances)+'\n')
        fl.write('Distances (atsp):\n')
        fl.write(str(ATSP_distances)+'\n')
    #build graphs in networkx format	
    gTSPGraph=nx.DiGraph()
    aTSPGraph=nx.DiGraph()
    aTSPGraph.add_nodes_from(GTSP_vertices)
    gTSPGraph.add_nodes_from(GTSP_vertices)
    aedges=[]
    gedges=[]
    for nxi in range(ATSP_distances.shape[0]):
        for nxj in range(ATSP_distances.shape[1]):
            if not nxi == nxj:
                gedges.append((GTSP_vertices[nxi],GTSP_vertices[nxj],GTSP_distances[nxi,nxj]))
                aedges.append((GTSP_vertices[nxi],GTSP_vertices[nxj],ATSP_distances[nxi,nxj]))
    aTSPGraph.add_weighted_edges_from(aedges)
    gTSPGraph.add_weighted_edges_from(gedges)
    
        
    with open("GLKH-1.1/GTSP_trans.gtsp",'w',encoding = 'utf-8') as f:
        f.write("NAME: GTSP_instance\n")
        f.write("TYPE: GTSP\n")	
        f.write("COMMENT: Instance for GLKH\n")	
        f.write("DIMENSION: "+str(len(D))+"\n")
        f.write("GTSP_SETS: "+str(len(fields)+1)+"\n")
        f.write("EDGE_WEIGHT_TYPE: EXPLICIT\n")
        f.write("EDGE_WEIGHT_FORMAT: FULL_MATRIX\n")
        f.write("EDGE_WEIGHT_SECTION\n")
        for GTSP_i in range(GTSP_distances.shape[0]):
            for GTSP_j in range(GTSP_distances.shape[1]):
                f.write(str(int(np.round(GTSP_distances[GTSP_i,GTSP_j]*scale))))
                if GTSP_j < GTSP_distances.shape[1]-1:
                    f.write(" ")
            f.write("\n")
        f.write("GTSP_SET_SECTION\n")
        setit=1
        for confL in Dlist:
            f.write(str(setit)+" ")
            setit=setit+1
            for citem in confL:
                f.write(str(citem)+" ")
            f.write("-1\n")
        f.write("EOF")
    with open("ATSP_trans.atsp",'w',encoding = 'utf-8') as f:
        f.write("NAME: ATSP_instance\n")
        f.write("TYPE: ATSP\n")	
        f.write("COMMENT: ATSP from GTSP\n")	
        f.write("DIMENSION: "+str(len(D))+"\n")
        f.write("EDGE_WEIGHT_TYPE: EXPLICIT\n")
        f.write("EDGE_WEIGHT_FORMAT: FULL_MATRIX\n")
        f.write("EDGE_WEIGHT_SECTION\n")
        for ATSP_i in range(ATSP_distances.shape[0]):
            for ATSP_j in range(ATSP_distances.shape[1]):
                f.write(str(int(np.round(ATSP_distances[ATSP_i,ATSP_j]*scale))))
                if ATSP_j < ATSP_distances.shape[1]-1:
                    f.write(" ")
            f.write("\n")
        f.write("EOF")
    os.chdir('GLKH-1.1')
    #Run GLKH
    GLKH_time=time.time()
    os.system('./GLKH GLKHparameters.par')
    GLKH_time=time.time()-GLKH_time
    #retrieve GLKH solution for GTSP
    with open('GTSP_trans.tour','r',encoding = 'utf-8') as f:
        lines = f.readlines()
    GLKH_order=[]
    for l in lines:
        if l[0].isnumeric():	
            GLKH_order.append(int(l)-1)
    while not GLKH_order[0]==0:
        GLKH_order.append(GLKH_order.pop(0))
    #GLKH_order2 will contain nodes in the form of (field,configuration)
    GLKH_order2=[]
    for GLKH_v in GLKH_order:
        GLKH_order2.append(GTSP_vertices[GLKH_v])
    #GLKH_order3 will contain pair of nodes, eg. (0,1),(1,4),(4,6)....
    GLKH_order3=[]
    #cost of the GLKH solution
    GLKH_sum=0
    for GLKHIT in range(len(GLKH_order2)-1):
        GLKH_order3.append((GLKH_order2[GLKHIT],GLKH_order2[GLKHIT+1]))
        GLKH_sum=GLKH_sum+dist(P,D[GLKH_order2[GLKHIT]],D[GLKH_order2[GLKHIT+1]],metric=metric)
    GLKH_order3.append((GLKH_order2[-1],GLKH_order2[0]))
    GLKH_sum=GLKH_sum+dist(P,D[GLKH_order2[-1]],D[GLKH_order2[0]],metric=metric)
    os.chdir('..')
    
     #test

    GLKHSOL = [GLKH_sum, GLKH_order3, GLKH_time]
    return [{"GLKHSOL": GLKHSOL}]
    
    #build Vroom instance from ATSP
    VROOM_instance={}
    VROOM_instance['matrices']={}
    VROOM_instance['matrices']['car']={}
    VROOM_instance['matrices']['car']['durations']=[]
    for VROOMit in range(len(GTSP_vertices)):
        VROOM_instance['matrices']['car']['durations'].append([])
        for VROOMit2 in range(len(GTSP_vertices)):
            VROOM_instance['matrices']['car']['durations'][VROOMit].append(int(np.round(ATSP_distances[VROOMit,VROOMit2]*scale)))
    VROOM_instance['vehicles']=[]
    VROOM_instance['vehicles'].append({'id':0,'start_index':0,'end_index':0})
    VROOM_instance['jobs']=[]
    for VROOMit in range(len(GTSP_vertices)):
        VROOM_instance['jobs'].append({'id':VROOMit,'location_index':VROOMit})
    with open("VROOMtest.json", "w") as outfile:
            json.dump(VROOM_instance, outfile, indent="\t", sort_keys=False)
    with open("log2.txt",'a+',encoding = 'utf-8') as fl:
        fl.write('VROOM:\n')
        fl.write(str(VROOM_instance)+'\n')
    VROOM_time=time.time()
    #call VROOM
    os.system('vroom/bin/vroom -i VROOMtest.json -o vroomsol.json')
    VROOM_time=time.time()-VROOM_time
    with open("vroomsol.json", "r") as outfile:
        VROOMdata=json.load(outfile)
    #retrieve VROOM solution for ATSP
    vroom_s=VROOMdata['routes'][0]['steps']
    VR_order=[0]
    for step in vroom_s:
        if step['type']=='job' and not step['id']==0:
            VR_order.append(step['id'])
    #convert into the TSP version (with double nodes), in case of using VROOM solution as starting tour for exact methods
    with open("VR_tourConc.txt",'w',encoding = 'utf-8') as f:
        f.write(str(len(D)*2)+'\n')
        for node in VR_order:
            f.write(str(node)+' ')
            f.write(str(node+len(D))+' ')
    #write atsp solution of vroom to be used by LKH as initial tour (if boost option is active)
    with open("VR_tourLKH.txt",'w',encoding = 'utf-8') as f:
        f.write('NAME : VR_tourLKH\n')
        f.write('COMMENT : input tour for LKH\n')
        f.write('TYPE : TOUR\n')
        f.write('DIMENSION : '+str(len(VR_order))+'\n')
        f.write('TOUR_SECTION\n')
        for node in VR_order:
            f.write(str(node+1)+'\n')
        f.write('-1 ')	
    #retrieve GTSP solution from ATSP solution (ignore any node but the first of each cluster)
    #VR_order2 will contain nodes in the form of (field,configuration)
    VR_order2=[]
    for VR_v in range(len(VR_order)):
        if VR_v==0:
            VR_order2.append(GTSP_vertices[VR_order[VR_v]])
        else:
            if not VR_order2[-1][0]==GTSP_vertices[VR_order[VR_v]][0]:
                VR_order2.append(GTSP_vertices[VR_order[VR_v]])
    #VR_order3 will contain pair of nodes, eg. [(0,1),(1,4)],[(1,4),(4,6)]....
    VR_order3=[]
    #cost of the GTSP solution
    VR_sum=0
    for VRIT in range(len(VR_order2)-1):
        VR_order3.append((VR_order2[VRIT],VR_order2[VRIT+1]))
        VR_sum=VR_sum+dist(P,D[VR_order2[VRIT]],D[VR_order2[VRIT+1]],metric=metric)
    VR_order3.append((VR_order2[-1],VR_order2[0]))
    VR_sum=VR_sum+dist(P,D[VR_order2[-1]],D[VR_order2[0]],metric=metric)
    #Distance matrix for symmetric TSP (doubled)
    #|U C'|
    #|C U |
    STSP_distances=np.zeros((2*len(D),2*len(D)))
    #U
    STSP_distances[:len(D),:len(D)]=2*GTSP_M
    #U
    STSP_distances[len(D):,len(D):]=2*GTSP_M
    #C and C'
    STSP_distances2=ATSP_distances.copy()
    for itLK in range(len(D)):
        STSP_distances2[itLK,itLK]=-2*GTSP_M
    STSP_distances[:len(D),len(D):]=np.transpose(STSP_distances2)
    STSP_distances[len(D):,:len(D)]=STSP_distances2
    #remove the minimum
    STSP_distances=STSP_distances-np.min(STSP_distances)
    #scaling
    STSP_distances=(np.round(STSP_distances*scale)).astype(np.int)
    with open("TSP_trans.tsp",'w',encoding = 'utf-8') as f:
        f.write("NAME: NTTP2TSP\n")
        f.write("TYPE: TSP\n")	
        f.write("COMMENT: conversion from ATSP to TSP\n")	
        f.write("DIMENSION: "+str(2*len(D))+"\n")
        f.write("EDGE_WEIGHT_TYPE: EXPLICIT\n")
        f.write("EDGE_WEIGHT_FORMAT: FULL_MATRIX\n")
        f.write("EDGE_WEIGHT_SECTION\n")
        for GTSP_i in range(STSP_distances.shape[0]):
            for GTSP_j in range(STSP_distances.shape[1]):
                f.write(str(STSP_distances[GTSP_i,GTSP_j]))
                if GTSP_j < STSP_distances.shape[1]-1:
                    f.write(" ")
            f.write("\n")
        f.write("EOF")
    with open("log2.txt",'a+',encoding = 'utf-8') as fl:
        fl.write('Distances (tsp):\n')
        fl.write(str(STSP_distances)+'\n')			
    #Lin–Kernighan–Helsgaun Algorithm
    LKH_time=time.time()
    if boost:
        os.system('LKH-2.0.9/LKH LKHparametersatspBOOST.par')
    else:
        os.system('LKH-2.0.9/LKH LKHparametersatsp.par')
    LKH_time=time.time()-LKH_time
    #retrieve LKH solution
    with open('LKHsolution.sol','r',encoding = 'utf-8') as f:
        lines = f.readlines()
    LKH_order=[]
    for l in lines:
        
        if l[0].isnumeric():	
            LKH_order.append(int(l)-1)
    print(LKH_order)
    #if not LKH_order[0]==LKH_order[1]-len(D):
#		buff=LKH_order[0]
#		LKH_order.remove(buff)
#		LKH_order.append(buff)
#		LKH_order.reverse()
    #remove dummy cities
#	for LKHit in range(len(D),len(LKH_order)):
#		LKH_order.remove(LKHit)
    #LKH_order2 will contain nodes in the form of (field,configuration)
    LKH_order2=[]
    for LKH_v in range(len(LKH_order)):
        if LKH_v==0:
            LKH_order2.append(GTSP_vertices[LKH_order[LKH_v]])
        else:
            #(ignore any node but the first of each cluster) to obtain the solution for GTSP
            if not LKH_order2[-1][0]==GTSP_vertices[LKH_order[LKH_v]][0]:
                LKH_order2.append(GTSP_vertices[LKH_order[LKH_v]])
    #LKH_order3 will contain pair of nodes, eg. (0,1),(1,4),(4,6)....
    LKH_order3=[]
    #cost of the LKH solution
    LKH_sum=0
    for LKHIT in range(len(LKH_order2)-1):
        LKH_order3.append((LKH_order2[LKHIT],LKH_order2[LKHIT+1]))
        LKH_sum=LKH_sum+dist(P,D[LKH_order2[LKHIT]],D[LKH_order2[LKHIT+1]],metric=metric)
    LKH_order3.append((LKH_order2[-1],LKH_order2[0]))
    LKH_sum=LKH_sum+dist(P,D[LKH_order2[-1]],D[LKH_order2[0]],metric=metric)
    
    #Concorde Algorithm
    CONC_time=time.time()
    if boost:
        os.system('concorde/TSP/concorde -t VR_tourConc.txt TSP_trans.tsp')
    else:
        os.system('concorde/TSP/concorde TSP_trans.tsp')
    CONC_time=time.time()-CONC_time
    #retrieve concorde solution
    with open("TSP_trans.sol",'r',encoding = 'utf-8') as f:
        lines = f.readlines()
    CONC_order=[]
    for l in range(len(lines)):
        if l>0:	
            line=lines[l].split()
            for n in line:
                CONC_order.append(int(n))
    if not CONC_order[0]==CONC_order[1]-len(D):
        buff=CONC_order[0]
        CONC_order.remove(buff)
        CONC_order.append(buff)
        CONC_order.reverse()
    #remove dummy cities
    for CONCit in range(len(D),len(CONC_order)):
        CONC_order.remove(CONCit)
    
    #CONC_order2 will contain nodes in the form of (field,configuration)	
    CONC_order2=[]
    for CONC_v in range(len(CONC_order)):
        if CONC_v==0:
            CONC_order2.append(GTSP_vertices[CONC_order[CONC_v]])
        else:
            #(ignore any node but the first of each cluster) to obtain the solution for GTSP
            if not CONC_order2[-1][0]==GTSP_vertices[CONC_order[CONC_v]][0]:
                CONC_order2.append(GTSP_vertices[CONC_order[CONC_v]])
    #CONC_order3 will contain pair of nodes, eg. (0,1),(1,4),(4,6)....
    CONC_order3=[]
    #cost of the concorde solution
    CONC_sum=0
    for CONCIT in range(len(CONC_order2)-1):
        CONC_order3.append((CONC_order2[CONCIT],CONC_order2[CONCIT+1]))
        CONC_sum=CONC_sum+dist(P,D[CONC_order2[CONCIT]],D[CONC_order2[CONCIT+1]],metric=metric)
    CONC_order3.append((CONC_order2[-1],CONC_order2[0]))
    CONC_sum=CONC_sum+dist(P,D[CONC_order2[-1]],D[CONC_order2[0]],metric=metric)
    
    
    
    
    
    
    CONCSOL=[CONC_sum,CONC_order3,CONC_time]
    VRSOL=[VR_sum,VR_order3,VROOM_time]
    LKHSOL=[LKH_sum,LKH_order3,LKH_time]
    GLKHSOL=[GLKH_sum,GLKH_order3,GLKH_time]
    
    return [{"CONCSOL":CONCSOL,"VRSOL":VRSOL,"LKHSOL":LKHSOL,"GLKHSOL":GLKHSOL},{"GTSP_grph":GTSP_grph,"ATSP_grph":ATSP_grph},{"gTSPGraph":gTSPGraph,"aTSPGraph":aTSPGraph}]

