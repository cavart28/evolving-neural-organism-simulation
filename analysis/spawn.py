import multiprocessing as mp,sys,runpy
if __name__=="__main__":
    mp.set_start_method("spawn"); sys.path.insert(0,'.')
    from ecosystem.experiment import brain_worth
    r=brain_worth("shells",[1,2],[50],1,2,lambda d:None); print("spawn ok",len(r))
