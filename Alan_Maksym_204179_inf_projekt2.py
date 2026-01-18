import sys
from PyQt5.QtWidgets import QApplication, QWidget, QPushButton, QTabWidget, QVBoxLayout, QSlider, QLabel, QHBoxLayout, QGridLayout, QTextEdit
from PyQt5.QtCore import Qt, QTimer, QPointF
from PyQt5.QtGui import QPainter, QColor, QPen, QPainterPath

class Rura :
    def __init__(self, punkty, grubosc = 12 ,kolor = Qt.gray):
        # Konwersja listy krotek na obiekty QPointF
        self.punkty = [QPointF(float(p[0]), float(p[1])) for p in punkty]
        self.grubosc = grubosc
        self.kolor_rury = kolor
        self.kolor_cieczy = QColor(0, 180, 255) # Jasny niebieski
        self.czy_plynie = False

    def ustaw_przeplyw(self, plynie) :
        self.czy_plynie = plynie

    def draw(self, painter):
        if len(self.punkty) < 2:
            return

        path = QPainterPath()
        path.moveTo (self.punkty[0])
        for p in self.punkty[1:]:
            path.lineTo(p)

        # 1. Rysowanie obudowy rury
        pen_rura = QPen(self.kolor_rury, self.grubosc, Qt.SolidLine, Qt.FlatCap, Qt.RoundJoin )
        painter.setPen(pen_rura)
        painter.setBrush(Qt.NoBrush)
        painter.drawPath(path)

        # 2. Rysowanie cieczy w srodku ( jesli plynie )
        if self.czy_plynie :
            pen_ciecz = QPen(self.kolor_cieczy, self.grubosc - 4, Qt.SolidLine, Qt.FlatCap, Qt.RoundJoin )
            painter.setPen(pen_ciecz)
            painter.drawPath(path)

class Zbiornik :
    def __init__(self, x, y, temp, width =100, height =140, nazwa =""):
        self.x = x; self.y = y
        self.width = width; self.height = height
        self.nazwa = nazwa
        self.pojemnosc = 100.0
        self.aktualna_ilosc = 0.0
        self.poziom = 0.0 # Wartosc 0.0 - 1.0
        self.temp = temp

    def dodaj_ciecz(self, ilosc, temper):
        wolne = self.pojemnosc - self.aktualna_ilosc
        dodano = min(ilosc, wolne)
        

        if self.poziom + ilosc > 0:
            nowa_temp = ((self.aktualna_ilosc * self.temp) + (ilosc * temper)) / (self.aktualna_ilosc + ilosc)
            self.temp = nowa_temp

        self.aktualna_ilosc += dodano
        self.aktualizuj_poziom()
        return dodano
    
    def usun_ciecz(self, ilosc):
        usunieto = min(ilosc, self.aktualna_ilosc)
        self.aktualna_ilosc -= usunieto

        self.aktualizuj_poziom()
        return usunieto
    
    def dodaj_temp(self, ile_c):
        dodano = min(ile_c, self.aktualna_ilosc)
        self.temp = self.temp + dodano

    def zmiana_temp(self, ile):
        self.temp = ile
        self.aktualizuj_poziom()

    def zmiana_poziomu(self, ile):
        self.aktualna_ilosc = ile
        self.aktualizuj_poziom()
    
    def aktualizuj_poziom(self):
        self.poziom = self.aktualna_ilosc/self.pojemnosc
    
    def czy_pusty(self): return self.aktualna_ilosc <= 0.1
    def czy_pelny(self): return self.aktualna_ilosc >= self.pojemnosc - 0.1

    # Punkty zaczepienia dla elementów
    def punkt_gora_srodek(self): return (self.x + self.width/2, self.y)
    def punkt_dol_srodek(self): return (self.x + self.width/2, self.y + self.height)
    def punkt_dla_grzalki(self): return (self.x + self.width/2 - 20, self.y + self.height - 25)

    def draw(self, painter):
        # 1. Rysowanie cieczy
        if self.poziom > 0:
            h_cieczy = self.height * self.poziom
            y_start = self.y + self.height - h_cieczy
            painter.setPen(Qt.NoPen)
            painter.setBrush(QColor(0, 120, 255, 200))
            painter.drawRect(int(self.x + 3), int(y_start), int(self.width - 6), int(h_cieczy - 2))

        # 2. Rysowanie obrysu
        pen = QPen(Qt.white, 4)
        pen.setJoinStyle(Qt.MiterJoin)
        painter.setPen(pen)
        painter.setBrush(Qt.NoBrush)
        painter.drawRect(int(self.x), int(self.y), int(self.width), int(self.height))

        # 3. Podpis
        painter.setPen(Qt.white)
        painter.drawText(int(self.x), int(self.y - 10), self.nazwa)
        painter.drawText(int(self.x + self.width/2 - 20 ), int(self.y + self.height/2), f"{self.temp:.2f}°C")
        painter.drawText(int(self.x + self.width/2 - 20 ), int(self.y + self.height/2 + 15), f"{self.poziom*100:.2f}%")

class Grzalka:
    def __init__(self, punkty, nazwa =""):
        
        self.x = punkty[0]; self.y = punkty[1]
        self.czy_grzeje = False

    def ustaw_grzanie(self, grzanie) :
        self.czy_grzeje = grzanie


    def draw(self, painter):
        path = QPainterPath()        
        p1 = QPointF(self.x, self.y)
        p2 = QPointF(self.x + 10, self.y + 10)
        p3 = QPointF(self.x + 20, self.y)
        p4 = QPointF(self.x + 30, self.y + 10)
        p5 = QPointF(self.x + 40, self.y)
        
        path.moveTo(p1)
        path.lineTo(p2) ; path.lineTo(p3) ; path.lineTo(p4)
        path.lineTo(p5)


        
        if self.czy_grzeje :
            pen = QPen(Qt.red, 5)
        else:
            pen = QPen(Qt.white, 4)

        painter.setPen(pen)
        painter.setBrush(Qt.NoBrush)
        painter.drawPath(path)
         

class Pompa :
    def __init__(self, x, y, nazwa =""):
        self.x = x; self.y = y
        self.radius = 14
        self.czy_wlaczona = False
        self.nazwa = nazwa

    def punkt_gora(self): return(self.x, self.y - self.radius)
    def punkt_dol(self): return(self.x, self.y + self.radius)

    def ustaw(self, stan):
        self.czy_wlaczona = stan
        
    def draw(self, painter):
        center = QPointF(self.x, self.y)

        if self.czy_wlaczona :
            pen = QPen(Qt.green, 5)
        else:
            pen = QPen(Qt.white, 4)
        pen.setJoinStyle(Qt.MiterJoin)
        painter.setPen(pen)
        painter.setBrush(Qt.NoBrush)
        painter.drawEllipse(center, self.radius, self.radius)

        painter.setPen(Qt.white)
        painter.drawText(int(self.x+20), int(self.y), self.nazwa) 

class SymulacjaKaskady(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle(" Kaskada: Dol -> Gora ")
        self.setFixedSize(900, 900)
        self.setStyleSheet("background-color: #222;")

        # --- Konfiguracja Zbiornikow ( schodkowo ) ---
        self.z1 = Zbiornik(400, 75, 0, nazwa ="Zbiornik 1")
    
        self.z2 = Zbiornik(500, 350, 0, nazwa ="Zbiornik 2")
        self.z3 = Zbiornik(650, 650, 0, nazwa ="Zbiornik 3")
        self.z4 = Zbiornik(250, 350, 0, nazwa ="Zbiornik 4")
        self.zbiorniki = [self.z1, self.z2, self.z3, self.z4]

        # --- Konfiguracja Elementów dynamicznych ---
        #Grzałka dla Z2
        self.grz = Grzalka(self.z2.punkt_dla_grzalki(), "g1")

        #pompa z Z1
        self.pom1 = Pompa(self.z1.x + self.z1.width/2, self.z1.y + self.z1.height + 50, "Pompa 1")
    
        # --- Konfiguracja Rur ---
        #Rura 0: Z1 Dol do Pompy
        p_start0 = self.z1.punkt_dol_srodek()
        p_koniec0 = self.pom1.punkt_gora()
        mid_y0 = (p_start0[1] + p_koniec0[1])/2
        self.rura0 = Rura ([
        p_start0, (p_start0[0], mid_y0), (p_koniec0[0], mid_y0), p_koniec0
        ])

        # Rura 1: Z1 (Dol) -> rozgałęzienie (Z2 i Z4)
        p_start = self.pom1.punkt_dol()
        p_koniec = (self.z1.x + self.z1.width/2, self.z1.y + self.z1.height + 100)
        mid_y = (p_start[1] + p_koniec[1])/2
    
        self.rura1 = Rura ([
            p_start, (p_start[0], mid_y), (p_koniec[0], mid_y), p_koniec
        ])

        #Rura2 Rura1 -> Z4 ( Gora )
        p_start2 = p_koniec
        p_koniec2 = self.z4.punkt_gora_srodek()

        self.rura2 = Rura ([
            p_start2, (p_koniec2[0], p_koniec[1]), p_koniec2
        ])

        # Rura 3: Rura1 -> Z2 ( Gora )
        p_start3 = p_koniec
        p_koniec3 = self.z2.punkt_gora_srodek()

        self.rura3 = Rura ([
            p_start3, (p_koniec3[0], p_start3[1]),  p_koniec3
        ])

        #Rura4 od z4 do złączenie Z2 i Z4
        p_start4 = self.z4.punkt_dol_srodek()
        p_koniec4 = ((self.z4.x+self.z2.x)/2, p_start4[1]+100)

        self.rura4 = Rura ([
            p_start4, (p_start4[0], p_koniec4[1]), p_koniec4
        ])

        # Rura 5: Z2 (Dol) -> złączenie Z2 i Z4
        p_start5 = self.z2.punkt_dol_srodek()
        p_koniec5 = p_koniec4
        mid_y5 = (p_start5[1] + p_koniec5[1])/2

        self.rura5 = Rura ([
            p_start5, (p_start5[0], mid_y5), (p_koniec5[0], mid_y5), p_koniec5
        ])

        # Rura 6: Z2iZ4 -> Z3 ( Gora )
        p_start6 = p_koniec5
        p_koniec6 = self.z3.punkt_gora_srodek()
        mid_y6 = (p_start6[1] + p_koniec6[1])/2

        self.rura6 = Rura ([
            p_start6, (p_start6[0], mid_y6), (p_koniec6[0], mid_y6), p_koniec6
        ])


        self.rury = [self.rura0, self.rura1, self.rura2, self.rura3, self.rura4, self.rura5, self.rura6]

        self.start_stop = QPushButton("Start / Stop", self)
        self.start_stop.setGeometry(5, 800, 100, 30)
        self.start_stop.setStyleSheet("background-color: #900; color: white;")

        self.label_z1_p = QLabel("Poziom Z1", self)
        self.label_z1_p.setGeometry(5,710,70,30)
        self.label_z1_p.setStyleSheet("background-color: #555; color: white;")
        self.slider_z1_p = QSlider(Qt.Horizontal, self)
        self.slider_z1_p.setGeometry(75, 710, 100, 30)
        self.slider_z1_p.setRange(0, 100)
        self.slider_z1_p.setValue(0)
        self.slider_z1_p.valueChanged.connect(self.zmien_poziom_z1)
        self.slider_z1_p.setStyleSheet("background-color: #555; color: white;")

        self.label_z1_t = QLabel("Temp. Z1", self)
        self.label_z1_t.setStyleSheet("background-color: #555; color: white;")
        self.label_z1_t.setGeometry(5,740,70,30)
        self.slider_z1_t = QSlider(Qt.Horizontal, self)
        self.slider_z1_t.setGeometry(75, 740, 100, 30)
        self.slider_z1_t.setRange(0, 300)
        self.slider_z1_t.setValue(0)
        self.slider_z1_t.valueChanged.connect(self.zmien_temp_z1)
        self.slider_z1_t.setStyleSheet("background-color: #555; color: white;")


        self.pompa_btn = QPushButton("Pompa wł/wył", self)
        self.pompa_btn.setGeometry(5, 770, 100, 30)
        self.pompa_btn.setStyleSheet("background-color: #090; color: white;")
        self.pompa_btn.clicked.connect(self.ustaw_pompe)


        #przyciski które były używane do testów
        #buttons_cfg = [
        #    ("Z1+", 150, self.napelnij_z1), ("Z1-", 180, self.oproznij_z1),
        #    ("Z2+", 210, self.napelnij_z2), ("Z2-", 240, self.oproznij_z2),
        #    ("Z3+", 270, self.napelnij_z3), ("Z3-", 300, self.oproznij_z3),
        #    ("Z4+", 330, self.napelnij_z4), ("Z4-", 360, self.oproznij_z4)
        #]
        #for txt, x, func in buttons_cfg:
        #    b = QPushButton(txt, self)
        #    b.setGeometry(x, 750, 30, 30)
        #    b.setStyleSheet("background-color: #090; color: white;")
        #    b.clicked.connect(func)

    def zmien_poziom_z1(self, zmiana) :self.z1.zmiana_poziomu(zmiana); self.update()
    def zmien_temp_z1(self, zmiana) :self.z1.zmiana_temp(zmiana); self.update()
        
    def ustaw_pompe(self):
        if not self.pom1.czy_wlaczona:
            self.pom1.czy_wlaczona = True
        elif self.pom1.czy_wlaczona:
            self.pom1.czy_wlaczona = False
        self.update()

    #funkcje do przycisków testowych
    #def napelnij_z1(self): self.z1.dodaj_ciecz(20, 30); self.update()
    #def oproznij_z1(self): self.z1.usun_ciecz(100); self.update()
    #def napelnij_z2(self): self.z2.dodaj_ciecz(20,60); self.update()
    #def oproznij_z2(self): self.z2.usun_ciecz(100); self.update()
    #def napelnij_z3(self): self.z3.dodaj_ciecz(10, 100); self.update()
    #def oproznij_z3(self): self.z3.usun_ciecz(100); self.update()
    #def napelnij_z4(self): self.z4.dodaj_ciecz(100, 20); self.update()
    #def oproznij_z4(self): self.z4.usun_ciecz(100); self.update()   




    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        # Najpierw rury (pod spodem ), potem zbiorniki
        for r in self.rury: r.draw(p)
        for z in self.zbiorniki: z.draw(p)
        self.grz.draw(p)
        self.pom1.draw(p)

class Alarmy(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle(" KA ")
        self.setStyleSheet("background-color: #222;")

        self.alarmy = QTextEdit()
        self.alarmy.setReadOnly(True)

        self.alarmy.setStyleSheet("color: white; font-size: 24px; ")
        self.layout1 = QVBoxLayout()
        self.setLayout(self.layout1)
        self.layout1.addWidget(self.alarmy)


    def dodaj_komunikat(self, raport =""):
        self.alarmy.append(raport)    


class Window(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle(" Kaskada: Dol -> Gora ")
        self.setFixedSize(1000, 900)
        self.setStyleSheet("background-color: #222;")
        
        #Zakładki i rozmieszczenie okien
        layout = QGridLayout()
        self.setLayout(layout)
        self.okno1 = SymulacjaKaskady()
        self.okno2 = Alarmy()
        tabwidget = QTabWidget()

        tabwidget.addTab(self.okno1, "Symulacja")
        tabwidget.addTab(self.okno2, "Alarmy")
    
        layout.addWidget(tabwidget, 0, 0)

        self.okno1.start_stop.clicked.connect(self.przelacz_symulacje)

        self.alarm_pompa = False 
        self.alarm_z3_wyslany = False
        self.alarm_grz_wyslany = False

        #Zegar
        self.timer = QTimer()
        self.timer.timeout.connect(self.logika_przeplywu)

        #parametry predkosci przeplywu i jak grzeje grzałka
        self.running = False
        self.flow_speed = 0.1
        self.grzanie = 1

    def komunikaty(self):
        #dodaje komunikat o pompie w oknie2
        if self.okno1.pom1.czy_wlaczona:
            if not self.alarm_pompa:
                self.okno2.dodaj_komunikat("-Pompa włączona")
                self.alarm_pompa = True
        else:
            if self.alarm_pompa:
                self.okno2.dodaj_komunikat("-Pompa wyłączona")
                self.alarm_pompa = False
        #dodaje komunikat o grzałce w oknie2
        if self.okno1.grz.czy_grzeje:
            if not self.alarm_grz_wyslany:
                self.okno2.dodaj_komunikat("-Grzałka włączona")
                self.alarm_grz_wyslany = True
        else:
            if self.alarm_grz_wyslany:
                if self.okno1.z2.temp >= 300:
                    self.okno2.dodaj_komunikat("-Osiągnięto 300°C w Z2")
                self.okno2.dodaj_komunikat("-Grzałka wyłączona")
                self.alarm_grz_wyslany = False
        
        #komunikat jak Z3 będzie pełne
        if self.okno1.z3.aktualna_ilosc >= 99 :
            if not self.alarm_z3_wyslany:
                self.okno2.dodaj_komunikat("-Z3 jest pełny!")
                self.alarm_z3_wyslany = True
        else:
            self.alarm_z3_wyslany = False
            
        
        
    def przelacz_symulacje(self):
        if self.running: 
            self.timer.stop()
            self.okno2.dodaj_komunikat("-Stop Symualcji")

            self.okno1.slider_z1_p.setEnabled(True)
            self.okno1.slider_z1_t.setEnabled(True)
            self.okno1.pompa_btn.setEnabled(True)
        else: 
            self.timer.start(20)
            self.okno2.dodaj_komunikat("-Start Symulacji")
            self.okno1.slider_z1_p.setEnabled(False)
            self.okno1.slider_z1_t.setEnabled(False)
            self.okno1.pompa_btn.setEnabled(False)

        self.running = not self.running
        
        
    def logika_przeplywu(self):

        #Grzanie grzałi
        #dla Grzałki w Z2
        self.okno1.grz.czy_grzeje = False
        if self.okno1.z2.aktualna_ilosc > 0 and self.okno1.z2.temp < 300:
            self.okno1.grz.czy_grzeje = True
            self.okno1.z2.dodaj_temp(self.grzanie)



        # 1. Przeplyw i Temperatura Z1 -> Z2 i z4
        plynie_1 = False
        plynie_2 = False    
        plynie_3 = False
        #pompa_wlaczona = True
        if not self.okno1.z1.czy_pusty() :
            if self.okno1.pom1.czy_wlaczona :
                ilosc = self.flow_speed + 0.2
            else:
                ilosc = self.flow_speed

            if not self.okno1.z2.czy_pelny and not self.okno1.z4.czy_pelny() :
                self.okno1.z1.usun_ciecz(ilosc)
                self.okno1.z2.dodaj_ciecz(ilosc/2, self.okno1.z1.temp)
                self.okno1.z4.dodaj_ciecz(ilosc/2, self.okno1.z1.temp)

                plynie_1 = True
                plynie_2 = True
                plynie_3 = True

            if not self.okno1.z2.czy_pelny() :
                self.okno1.z1.usun_ciecz(ilosc)                
                self.okno1.z2.dodaj_ciecz(ilosc, self.okno1.z1.temp)

                plynie_1 = True
                plynie_3 = True

            if not self.okno1.z4.czy_pelny() :
                self.okno1.z1.usun_ciecz(ilosc)
                self.okno1.z4.dodaj_ciecz(ilosc, self.okno1.z1.temp)

                plynie_1 = True
                plynie_2 = True        

        #self.okno1.pom1.ustaw(pompa_wlaczona)
        self.okno1.rura0.ustaw_przeplyw(plynie_1)
        self.okno1.rura1.ustaw_przeplyw(plynie_1)
        self.okno1.rura2.ustaw_przeplyw(plynie_2)
        self.okno1.rura3.ustaw_przeplyw(plynie_3)

        # 2. Przeplyw i Temperatura Z2 i Z4 -> złączenie z2 Z4
        plynie_4 = False
        plynie_5 = False
        plynie_6 = False
        if self.okno1.z2.aktualna_ilosc > 0 and not self.okno1.z3.czy_pelny():
            ilosc = self.okno1.z2.usun_ciecz(self.flow_speed)
            self.okno1.z3.dodaj_ciecz(ilosc, self.okno1.z2.temp)
            plynie_5 = True

        if self.okno1.z4.aktualna_ilosc > 0 and not self.okno1.z3.czy_pelny():
            ilosc = self.okno1.z4.usun_ciecz(self.flow_speed)
            self.okno1.z3.dodaj_ciecz(ilosc, self.okno1.z4.temp)
            plynie_4 = True

        if plynie_4 or plynie_5:
            plynie_6 = True


        self.okno1.rura4.ustaw_przeplyw(plynie_4)
        self.okno1.rura5.ustaw_przeplyw(plynie_5)
        self.okno1.rura6.ustaw_przeplyw(plynie_6)

        self.komunikaty()
        self.update()


    
if __name__== '__main__' :
    app = QApplication(sys.argv)
    okno = Window()
    okno.show()
    sys.exit(app.exec_())