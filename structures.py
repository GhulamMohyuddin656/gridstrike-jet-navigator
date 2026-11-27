class queue:
    def __init__(self):
        self.items=[]
        self.head=0
    def push(self,x):
        self.items.append(x)
    def pop(self):
        x=self.items[self.head]
        self.head+=1
        return x
    def is_empty(self):
        return self.head>=len(self.items)

class stack:
    def __init__(self):
        self.items=[]
    
    def push(self,x):
        self.items.append(x)
    
    def pop(self):
        return self.items.pop()
    
    def is_empty(self):
        return len(self.items)==0
    