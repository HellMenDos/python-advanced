class MroClass():
    def __init__(self):
        print("MroClass init")

class ParentClass(MroClass):
    def __init__(self):
        print("ParentClass init")
        super().__init__()


class Parent2Class(MroClass):
    def __init__(self):
        print("ParentClass2 init")
        super().__init__()


class Child2Class(Parent2Class):
    def __init__(self):
        print("ChildClass2 init")
        super().__init__()

class Child1Class(ParentClass):
    def __init__(self):
        print("ChildClass1 init")
        super().__init__()
        
        
class Child3Class(Child1Class, Child2Class):
    def __init__(self):
        print("ChildClass init")
        super().__init__()
        
        
data = Child3Class()