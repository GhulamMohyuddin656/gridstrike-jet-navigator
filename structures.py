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


# Merge Sort

def merge_sort(items):
    if len(items)<=1:
        return items
    mid=len(items)//2
    left=merge_sort(items[:mid])
    right=merge_sort(items[mid:])
    return merge(left,right)

def merge(left,right):
    result=[]
    i=0
    j=0
    while i<len(left) and j<len(right):
        if left[i][0]<=right[j][0]:
            result.append(left[i])
            i+=1
        else:
            result.append(right[j])
            j+=1
    while i<len(left):
        result.append(left[i])
        i+=1
    while j<len(right):
        result.append(right[j])
        j+=1
    return result


class UnionFind:
    def __init__(self):
        self.parent={}
    
    def find(self,x):
        if x not in self.parent:
            self.parent[x]=x
        while self.parent[x]!=x:
            self.parent[x]=self.parent[self.parent[x]]
            x=self.parent[x]
        return x
    
    def union(self,a,b):
        ra=self.find(a) #representative of a
        rb=self.find(b) #representative of b
        if ra==rb:
            return False
        self.parent[ra]=rb
        return True
            