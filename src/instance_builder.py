from PTDPUtils import cover

def build_cover_clusters(P,F):

    D={}
    clusters = []

    #configurazione iniziale
    
    D[(0,1)] = [0,0,0,0]

    #ciclo su field

    for i, field in enumerate(F, start=1):

        

        #trova configurazioni che coprono il field
        configs = cover(P, field)

        if len(configs) == 0:
            raise ValueError(f"Nessuna configurazione per field{field}")
        
        cluster = []
        
        #ciclo sulle configurazioni del field i-esimo

        for j, cfg in enumerate(configs, start=1):
        
            node_id = (i,j)
            D[node_id] = cfg
            cluster.append(node_id)

        clusters.append(cluster)

    return D, clusters