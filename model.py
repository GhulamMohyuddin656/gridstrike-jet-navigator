
SIZE=15
START=(7,1)
GOAL=(15,14)
START_ENERGY=10
DESTROY_ENERGY=2 #ENERGY EXPENDITURE TO DESTROY BLUE OBSTACLE
DESTROY_COST=5 
BONUS_ENERGY=3 #B+
PENALTY_COST=5 #B-

#(DX,DY,COST)
MOVES={
    "R": (1,0,2),
    "L": (-1,0,-1),
    "U": (0,1,2),
    "D": (0,-1,-1),
    "UR":(1,1,3),
    "UL": (-1,1,-3)
}

DIR_NAMES = {"R": "Right", "L": "Left", "U": "Up", "D": "Down",
             "UR": "Up-Right", "UL": "Up-Left"}


def load_grid(path):
    f=open(path)
    lines=f.read().split("\n") #Split at new line
    f.close()
    grid={}
    y=SIZE
    for line in lines:
        if line.strip()=="":
            continue
        x=1
        for part in line.split(): # split data based on spaces
            grid[(x,y)]=part
            x+=1
        y-=1
        return grid
    
def inside(x,y): #Check if model is in grid
    return 1<=x<=SIZE and 1<=y<=SIZE
        
def is_blue(cell):
    return cell=="B" or cell=="B+" or cell=="B-"


class State:
    #Robot's state : position energy,destroyed cells,used bonus/penalty cells
    
    def __init__(self,x,y,energy,destroyed,used,cost,parent,actions):
        self.x=x
        self.y=y
        self.energy=energy
        self.destroyed=destroyed
        self.used=used
        self.cost=cost
        self.parent=parent
        self.action=actions
        
    def key(self):
        return(self.x,self.y,self.energy,self.destroyed,self.used)
    
    def make_start():
        
        return State(START[0], START[1], START_ENERGY, frozenset(), frozenset(), 0, None, [])
    
    
    
    def successors(state, grid):
    
        result = []
        for name in MOVES:
            dx, dy, move_cost = MOVES[name]
            nx = state.x + dx
            ny = state.y + dy
            if not inside(nx, ny):
                continue
            cell = grid[(nx, ny)]
            if cell == "O":                       # permanent obstacle
                continue
            energy = state.energy
            cost = state.cost
            destroyed = state.destroyed
            used = state.used
            actions = []
            if is_blue(cell) and (nx, ny) not in destroyed:
                if energy < DESTROY_ENERGY:       # energy kam, destroy nahi ho sakta
                    continue
                energy -= DESTROY_ENERGY
                cost += DESTROY_COST
                destroyed = destroyed | {(nx, ny)}
                actions.append(("destroy", name, (nx, ny)))
            cost += move_cost
            actions.append(("move", name, (nx, ny)))
            if cell == "B+" and (nx, ny) not in used:
                energy += BONUS_ENERGY
                used = used | {(nx, ny)}
                actions.append(("bonus", name, (nx, ny)))
            if cell == "B-" and (nx, ny) not in used:
                cost += PENALTY_COST
                used = used | {(nx, ny)}
                actions.append(("penalty", name, (nx, ny)))
            result.append(State(nx, ny, energy, destroyed, used, cost, state, actions))
        return result
    
    def build_path(state):
        steps=[]
        while state.parent is not None:
            steps.append(state.action)
            state=state.parent
        steps.reverse()
        result=[]
        for acts in steps:
            for a in acts:
                result.append(a)
        return result
    
    
    def describe(action):
        kind, name, cell = action
        where = "(%d,%d)" % (cell[0], cell[1])
        if kind == "move":
            return "Move %s to %s" % (DIR_NAMES[name], where)
        if kind == "destroy":
            return "Destroy blue obstacle at %s (shooting %s): -%d energy, +%d cost" % (
                where, DIR_NAMES[name], DESTROY_ENERGY, DESTROY_COST)
        if kind == "bonus":
            return "Bonus at %s: +%d energy" % (where, BONUS_ENERGY)
        return "Penalty at %s: +%d cost" % (where, PENALTY_COST)