import bisect
class Memtable:
    def __init__(self,max_size=100):
        self.data={}; self.max_size=max_size
    def put(self,key,value): self.data[key]=value
    def get(self,key): return self.data.get(key)
    def is_full(self): return len(self.data)>=self.max_size
    def flush(self):
        items=sorted(self.data.items()); self.data={}; return items
class SSTable:
    def __init__(self,data): self.keys=[k for k,v in data]; self.values=[v for k,v in data]
    def get(self,key):
        i=bisect.bisect_left(self.keys,key)
        if i<len(self.keys) and self.keys[i]==key: return self.values[i]
        return None
class LSMTree:
    def __init__(self,memtable_size=100):
        self.memtable=Memtable(memtable_size); self.sstables=[]
    def put(self,key,value):
        self.memtable.put(key,value)
        if self.memtable.is_full():
            data=self.memtable.flush(); self.sstables.insert(0,SSTable(data))
    def get(self,key):
        v=self.memtable.get(key)
        if v is not None: return v
        for sst in self.sstables:
            v=sst.get(key)
            if v is not None: return v
        return None
    def compact(self):
        if len(self.sstables)<2: return
        merged={}
        for sst in reversed(self.sstables):
            for k,v in zip(sst.keys,sst.values): merged[k]=v
        self.sstables=[SSTable(sorted(merged.items()))]
if __name__=="__main__":
    lsm=LSMTree(10)
    for i in range(50): lsm.put(f"key-{i:03d}",f"val-{i}")
    assert lsm.get("key-025")=="val-25"
    assert lsm.get("key-049")=="val-49"
    assert lsm.get("key-999") is None
    assert len(lsm.sstables)>=4
    lsm.compact()
    assert len(lsm.sstables)==1
    assert lsm.get("key-025")=="val-25"
    print(f"LSM: {len(lsm.sstables)} sstable(s) after compaction")
    print("All tests passed!")
