import math
import random


class OELC:

    def __init__(self, sstrike, skurs, srefzins, sfinauf, sA, sBezug, stype):
        if ((stype == "short") or (stype  == "long")):
            self.ktype = stype
        else:
            return "Dieser Typ ist nicht passend. Nutze short oder long."
        self.startstrike = sstrike
        self.strike = sstrike
        self.kurs = skurs
        self.refzins = srefzins
        self.finauf = sfinauf
        self.tage = 0
        self.knock_out = False
        self.A = sA
        if self.ktype == "long":
            self.intType = 1
        else:
            self.intType = -1
        self.barriere = (1 + self.A*self.intType) * self.strike
        self.bezugsverhältnis = sBezug
        self.restwert = 0
    
    def price(self):
        if self.ktype == "long":
            return (self.kurs - self.strike) * self.bezugsverhältnis
        else:
            return (self.strike - self.kurs) * self.bezugsverhältnis
    
    def getHebel(self):
        if self.price() <= 0:
            self.hebel = 0
        else:
            return abs(self.kurs / self.price())
    
    def setKurs(self, nKurs):
        self.kurs = nKurs
        self.hebel = self.getHebel()
        self.checkKO()

    def checkKO(self):
        if self.ktype == "long":
            if self.kurs <= self.barriere:
                self.knock_out = True
        if self.ktype == "short":
            if self.kurs >= self.barriere:
                self.knock_out = True
        self.restwert = max(self.intType * self.kurs - self.intType * self.strike, 0) * self.bezugsverhältnis

    def getKurs(self):
        return self.kurs

    def setRefzins(self, nRefzins):
        self.refzins = nRefzins

    def getRefzins(self):
        return self.refzins

    def setFinauf(self, nFinauf):
        self.finauf = nFinauf

    def getFinauf(self):
        return self.finauf

    def setHebel(self, nHebel):
        self.hebel = nHebel

    def setTage(self, nTage):
        self.tage = nTage

    def getTage(self):
        return self.tage
    
    def tagVor(self):
        self.checkKO()
        if self.knock_out == False:
            self.scheinUpdate()
    
    def tageVor(self, zTage):
        for x in range(zTage*10):
            if self.knock_out == False:
                self.tagVor()
            else:
                return


    '''
    def tageVor(self, zTage):
        for x in range(zTage*10):
            if self.ktype == "long":
                if self.kurs <= self.barriere:
                    self.knock_out = True
                    self.restwert = max(self.kurs - self.strike, 0) * self.bezugsverhältnis
                    return
                else:
                    self.scheinUpdate()
            if self.ktype == "short":
                if self.kurs >= self.barriere:
                    self.knock_out = True
                    self.restwert = max(self.strike - self.kurs, 0) * self.bezugsverhältnis
                    return
                else: self.scheinUpdate()
    '''
    def scheinUpdate(self):
        self.strike *= math.exp((self.refzins + self.finauf*self.intType) * 1 / 3600)
        self.barriere = (1 + self.A*self.intType) * self.strike
        self.hebel = self.getHebel() 

    def zeitVor(self, gTage):
        if self.knock_out == True:
            return "Dieser Schein ist bereits Knock-out."
        if (gTage > self.tage):
            self.diff = gTage - self.tage
            self.update(self.diff)
        else: 
            print(f"Angegebener Gesamtzeitraum ist kleiner als der bereits vergangene Zeitraum: {self.tage}")

    def update(self, gTage):
        if gTage <= 0:
            print("Zeiraum muss größer als 0 sein.")
            return
        if self.ktype == "long":
            for x in range(gTage):
                self.tage += 1
                mu, sigma, dt = 0.03, 0.2, 0.001
                nkurs = self.kurs * math.exp((mu - sigma**2 / 2) * dt + sigma * math.sqrt(dt) * random.gauss(0, 1))
                self.kurs = nkurs
                if nkurs <= self.barriere:
                    self.restwert = max(self.kurs - self.strike, 0) * self.bezugsverhältnis
                    print(f"Knock-out passiert an Tag: {self.tage/10}. Mit Restwert: {self.restwert}.")
                    self.knock_out = True
                    return
                else: 
                    self.strike *= math.exp((self.refzins + self.finauf) * 0.001)
                    self.barriere = (1 + self.A) * self.strike
        else:
            for x in range(gTage):
                self.tage += 1
                nkurs = self.kurs*math.exp((0.03-((0.2**2)/2)*(0.001)+(0.2*math.sqrt(0.001)*random.gauss(0, 1))))
                self.kurs = nkurs
                if nkurs >= self.barriere:
                    self.restwert = max(self.kurs - self.strike, 0) * self.bezugsverhältnis
                    print(f"Knock-out passiert an Tag: {self.tage/10}. Mit Restwert: {self.restwert}.")
                    self.knock_out = True
                    
                    return
                else: 
                    self.strike *= math.exp((self.refzins - self.finauf) * 1 / 3600)
                    self.barriere = (1 - self.A) * self.strike

def simulation(days):
    counter = 0
    percentage = 0
    for x in range(20000):
        x = OELC(5370, 5700, 0.03, 0.015, 0.015, 1, "long")
        x.zeitVor(1000*days)
        if x.knock_out == True:
            counter += 1
    percentage = counter / 10000 * 100
    return percentage
    #return (f"Von 10.000 sind {counter} in den KO gelaufen. Das sind {(percentage)}%")

def schein():
    y = OELC(float(input("Enter Startstrike: ")),
             float(input("Enter Startkurs: ")),
             float(input("Enter Refzins: ")),
             float(input("Enter Finauf: ")),
             float(input("Enter A: ")),
             float(input("Enter Bezugsverhältnis: ")),
             input("Enter Typ: "))
    return y

