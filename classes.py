class goblin:
    def defend(self):
        return dict(health = 7, armor = 11)
    def attack(self):
        return dict(accuracy = 2, power = 3, damtype = "slash")
    
class troll:
    def defend(self):
        return dict(health = 20, armor = 14)
    def attack(self):
        return dict(accuracy = 4, power = 15, damtype = "smash")
    
class helmed_horror:
    def defend(self):
        return dict(health = 15, armor = 16)
    def attack(self):
        return dict(accuracy = 8, power = 8, damtype = "slash")
    
class man:
    def defend(self):
        return dict(health = 10, armor = 13)
    def attack(self):
        return dict(accuracy = 3, power = 7, damtype = "pirce")
    
class custom:
    def defend(self, health, armor):
        return dict(health = health, armor = armor)
    def attack(self, accuracy, power, damtype="slash"):
        return dict(accuracy = accuracy, power = power, damtype = damtype)