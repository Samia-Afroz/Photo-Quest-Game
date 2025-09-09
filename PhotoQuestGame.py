from OpenGL.GL import*
from OpenGL.GLUT import*
from OpenGL.GLU import*
import math
import random
import time

game_state="menu"
current_level=1
max_level=3

camera_pos=[0,400,400]
camera_target=[0,0,0]
camera_angle_h=0
camera_angle_v=0
first_person_mode=False
player_pos=[0,0,30]
player_angle=0

keys_pressed={'w':False,'s':False,'a':False,'d':False,'z':False,'x':False,'up':False,'down':False,'left':False,'right':False}
movement_speed=3.0
rotation_speed=2.5

shots_remaining=10
score=0
accuracy_threshold=70
time_remaining=180
start_time=0
pause_start_time=0

avatar_types=["Wildlife Photographer","Street Photographer","Landscape Photographer"]
avatar_descriptions=["Nature specialist with stealth abilities, +15% animal bonus","Urban expert with architectural eye, +15% building bonus","Scenic master with weather resistance, +15% landscape bonus"]
avatar_colors=[(0.2,0.6,0.2),(0.2,0.3,0.7),(0.6,0.4,0.1)]
selected_avatar=0

environments=["Mystic Jungle","Neon Metropolis","Ancient Desert"]
environment_descriptions=["Dense tropical paradise with exotic wildlife","Futuristic cityscape with towering architecture","Vast desert with mysterious ruins and cacti"]
current_environment=0

zoom_level=1.0
focus_mode="auto"
camera_shake=0

targets=[]
captured_photos=[]

cheat_mode=False
auto_focus_cheat=False
cheat_rotation=0

weather_intensity=0.0
lighting_condition="day"
weather_type="clear"
weather_particle_time=0

equipment_unlocked={"telephoto":False,"wide_angle":False,"macro":False,"night_vision":False}
current_lens="standard"

GRID_LENGTH=800
fovY=60

menu_animation=0
target_animation=0
environment_animation=0

class Target:
    def __init__(self,x,y,z,target_type,size=30):
        self.x=x
        self.y=y
        self.z=z
        self.original_pos=[x,y,z]
        self.target_type=target_type
        self.size=size
        self.movement_pattern=random.choice(["static","circular","linear","figure8"])
        self.movement_speed=random.uniform(0.8,2.5)
        self.movement_time=0
        self.captured=False
        self.visibility=1.0
        self.pulse_scale=1.0
        self.direction=random.uniform(0,360)
        self.health=100
        self.special_properties=[]

    def update(self):
        if self.captured:
            return
        self.movement_time+=0.025
        self.pulse_scale=1.0+0.15*math.sin(self.movement_time*5)
        if self.movement_pattern=="circular":
            radius=100
            self.x=self.original_pos[0]+radius*math.cos(self.movement_time*self.movement_speed)
            self.y=self.original_pos[1]+radius*math.sin(self.movement_time*self.movement_speed)
        elif self.movement_pattern=="linear":
            self.x+=self.movement_speed*3*math.cos(math.radians(self.direction))
            self.y+=self.movement_speed*3*math.sin(math.radians(self.direction))
        elif self.movement_pattern=="figure8":
            t=self.movement_time*self.movement_speed
            self.x=self.original_pos[0]+80*math.sin(t)
            self.y=self.original_pos[1]+60*math.sin(2*t)
        if abs(self.x)>GRID_LENGTH//2-80:
            self.direction=180-self.direction
            self.x=max(-GRID_LENGTH//2+80,min(GRID_LENGTH//2-80,self.x))
        if abs(self.y)>GRID_LENGTH//2-80:
            self.direction=-self.direction
            self.y=max(-GRID_LENGTH//2+80,min(GRID_LENGTH//2-80,self.y))

    def draw(self):
        if self.captured:
            return
        glPushMatrix()
        glTranslatef(self.x,self.y,self.z)
        glScalef(self.pulse_scale,self.pulse_scale,self.pulse_scale)
        if self.target_type=="animal":
            self.draw_enhanced_animal()
        elif self.target_type=="building":
            self.draw_enhanced_building()
        elif self.target_type=="cactus":
            self.draw_enhanced_cactus()
        elif self.target_type=="landmark":
            self.draw_enhanced_landmark()
        elif self.target_type=="bird":
            self.draw_flying_bird()
        elif self.target_type=="vehicle":
            self.draw_vehicle()
        glPopMatrix()

    def draw_enhanced_animal(self):
        glColor3f(0.8,0.6,0.2)
        gluSphere(gluNewQuadric(),self.size,16,16)
        for ear_x in[-0.7,0.7]:
            glPushMatrix()
            glTranslatef(ear_x*self.size,0,self.size*0.6)
            glColor3f(0.7,0.5,0.1)
            gluSphere(gluNewQuadric(),self.size*0.3,10,10)
            glPopMatrix()
        for eye_x in[-0.3,0.3]:
            glPushMatrix()
            glTranslatef(eye_x*self.size,self.size*0.8,self.size*0.4)
            glColor3f(1,1,1)
            gluSphere(gluNewQuadric(),5,8,8)
            glTranslatef(0,2,0)
            glColor3f(0,0,0)
            gluSphere(gluNewQuadric(),2,6,6)
            glPopMatrix()
        glPushMatrix()
        glTranslatef(0,self.size*0.9,self.size*0.2)
        glColor3f(0.2,0.2,0.2)
        gluSphere(gluNewQuadric(),3,6,6)
        glPopMatrix()
        glPushMatrix()
        glTranslatef(0,-self.size*0.8,self.size*0.3)
        glRotatef(45+20*math.sin(self.movement_time*3),1,0,0)
        glColor3f(0.7,0.5,0.1)
        gluCylinder(gluNewQuadric(),3,1,self.size*0.6,8,8)
        glPopMatrix()

    def draw_enhanced_building(self):
        segments = 3
        for i in range(segments):
            height_ratio = (segments - i) / segments
            width_ratio = 0.8 + i * 0.1
            glPushMatrix()
            glTranslatef(0, 0, i * self.size * 0.6)
            glScalef(width_ratio, width_ratio, height_ratio)
            color_intensity = 0.4 + i * 0.15
            glColor3f(color_intensity, color_intensity, 0.6 + i * 0.1)
            glutSolidCube(self.size)
            glPopMatrix()
        glColor3f(1.0, 1.0, 0.7)
        window_glow = 0.8 + 0.2 * math.sin(self.movement_time * 4)
        glColor3f(window_glow, window_glow, 0.4 + window_glow * 0.3)
        for floor in range(segments):
            for i in range(-2, 3):
                for j in range(-2, 3):
                    if abs(i) == 2 or abs(j) == 2:
                        glPushMatrix()
                        window_z = floor * self.size * 0.6 + self.size * 0.25
                        glTranslatef(i * self.size * 0.15, j * self.size * 0.15, window_z)
                        glutSolidCube(self.size * 0.08)
                        glPopMatrix()
        glPushMatrix()
        glTranslatef(0, 0, segments * self.size * 0.8)
        glColor3f(0.8, 0.8, 0.8)
        gluCylinder(gluNewQuadric(), 1, 1, 15, 6, 6)
        glTranslatef(0, 0, 15)
        blink = math.sin(self.movement_time * 8) > 0
        if blink:
            glColor3f(1, 0.2, 0.2)
        else:
            glColor3f(0.3, 0.1, 0.1)
        gluSphere(gluNewQuadric(), 3, 6, 6)
        glPopMatrix()

    def draw_enhanced_cactus(self):
        segments = 5
        for i in range(segments):
            glPushMatrix()
            segment_height = self.size * 0.4
            glTranslatef(0, 0, i * segment_height)
            green_intensity = 0.3 + (segments - i) * 0.1
            glColor3f(0.1, green_intensity, 0.1)
            radius_top = self.size * 0.35 * (1 - i * 0.05)
            radius_bottom = self.size * 0.4 * (1 - i * 0.05)
            gluCylinder(gluNewQuadric(), radius_bottom, radius_top, segment_height, 12, 4)
            glPopMatrix()
        arm_configs = [(0.6, 90, 0.6), (-0.4, -90, 0.8), (0.3, 45, 1.2)]
        for arm_offset, arm_angle, arm_height_ratio in arm_configs:
            glPushMatrix()
            arm_height = self.size * arm_height_ratio
            glTranslatef(0, self.size * arm_offset, arm_height)
            glRotatef(arm_angle, 0, 0, 1)
            glRotatef(90, 1, 0, 0)
            glColor3f(0.15, 0.5, 0.15)
            gluCylinder(gluNewQuadric(), self.size * 0.2, self.size * 0.15, self.size * 0.6, 8, 4)
            glPopMatrix()
        glColor3f(0.9, 0.9, 0.7)
        for spine_ring in range(8):
            for spine_i in range(12):
                glPushMatrix()
                ring_height = spine_ring * self.size * 0.25
                angle = spine_i * 30
                glTranslatef(0, 0, ring_height)
                glRotatef(angle, 0, 0, 1)
                glTranslatef(self.size * 0.35, 0, 0)
                glRotatef(45, 0, 1, 0)
                gluCylinder(gluNewQuadric(), 0.5, 0.2, 8, 4, 4)
                glPopMatrix()
        if int(self.movement_time * 10) % 40 < 20:
            glPushMatrix()
            glTranslatef(0, 0, segments * self.size * 0.4)
            glColor3f(1.0, 0.3, 0.5)
            for petal in range(8):
                glPushMatrix()
                glRotatef(petal * 45, 0, 0, 1)
                glTranslatef(8, 0, 0)
                glScalef(1, 0.3, 0.1)
                glutSolidSphere(5, 6, 4)
                glPopMatrix()
            glColor3f(1.0, 1.0, 0.3)
            gluSphere(gluNewQuadric(), 4, 8, 8)
            glPopMatrix()

    def draw_enhanced_landmark(self):
            glRotatef(self.movement_time * 25, 0, 0, 1)
            glPushMatrix()
            glColor3f(0.6, 0.6, 0.4)
            glScalef(2, 2, 0.2)
            glutSolidCube(self.size)
            glPopMatrix()
            segments = 6
            for i in range(segments):
                glPushMatrix()
                segment_height = self.size * 0.3
                z_offset = i * segment_height
                glTranslatef(0, 0, z_offset)
                gold_intensity = 0.8 + 0.2 * math.sin(self.movement_time * 3 + i)
                glColor3f(gold_intensity, gold_intensity * 0.8, 0.2)
                scale = 1.0 - i * 0.1
                glScalef(scale, scale, 1)
                glutSolidCube(self.size * 0.8)
                glPopMatrix()
            glPushMatrix()
            glTranslatef(0, 0, segments * self.size * 0.3)
            glRotatef(self.movement_time * 60, 1, 1, 0)
            crystal_glow = 0.7 + 0.3 * math.sin(self.movement_time * 6)
            glColor3f(0.3, crystal_glow, crystal_glow)
            glutSolidSphere(self.size * 0.4, 8, 8)
            glPopMatrix()

    def draw_flying_bird(self):
            glColor3f(0.3, 0.2, 0.1)
            glScalef(1.5, 0.8, 0.6)
            glutSolidCube(self.size * 0.6)
            wing_angle = 30 * math.sin(self.movement_time * 8)
            for wing_side in [-1, 1]:
                glPushMatrix()
                glTranslatef(wing_side * self.size * 0.4, 0, 0)
                glRotatef(wing_angle * wing_side, 0, 1, 0)
                glColor3f(0.4, 0.3, 0.2)
                glScalef(0.8, 2, 0.1)
                glutSolidCube(self.size * 0.4)
                glPopMatrix()
            glPushMatrix()
            glTranslatef(0, self.size * 0.6, self.size * 0.2)
            glColor3f(0.35, 0.25, 0.15)
            gluSphere(gluNewQuadric(), self.size * 0.25, 8, 8)
            glTranslatef(0, self.size * 0.3, 0)
            glColor3f(1, 0.6, 0.2)
            gluCylinder(gluNewQuadric(), 2, 1, 8, 6, 6)
            glPopMatrix()

    def draw_vehicle(self):
            glColor3f(0.2, 0.4, 0.8)
            glScalef(2, 1, 0.6)
            glutSolidCube(self.size)
            glPushMatrix()
            glTranslatef(0, 0, -self.size * 0.5)
            hover_glow = 0.5 + 0.3 * math.sin(self.movement_time * 6)
            glColor3f(0.2, hover_glow, 1.0)
            glScalef(2.2, 1.2, 0.1)
            glutSolidCube(self.size * 0.8)
            glPopMatrix()
            glColor3f(0.7, 0.9, 1.0)
            for window_x in [-0.6, 0.6]:
                glPushMatrix()
                glTranslatef(window_x * self.size, 0, self.size * 0.2)
                glScalef(0.3, 0.8, 0.4)
                glutSolidCube(self.size * 0.4)
                glPopMatrix()

def draw_enhanced_player():
        glPushMatrix()
        glTranslatef(player_pos[0], player_pos[1], player_pos[2])
        glRotatef(player_angle, 0, 0, 1)
        avatar_color = avatar_colors[selected_avatar]
        for leg_x in [-6, 6]:
            glPushMatrix()
            glTranslatef(leg_x, 0, 0)
            glColor3f(*avatar_color)
            gluCylinder(gluNewQuadric(), 4, 3, 20, 8, 8)
            glTranslatef(0, 8, 0)
            glColor3f(0.1, 0.1, 0.1)
            glScalef(1, 2, 0.5)
            glutSolidCube(6)
            glPopMatrix()
        glPushMatrix()
        glTranslatef(0, 0, 20)
        glColor3f(*avatar_color)
        gluCylinder(gluNewQuadric(), 15, 12, 25, 12, 12)
        glTranslatef(0, 0, 12)
        glColor3f(0.4, 0.2, 0.1)
        gluCylinder(gluNewQuadric(), 16, 16, 3, 16, 4)
        glPopMatrix()
        for arm_x in [-18, 18]:
            glPushMatrix()
            glTranslatef(arm_x, 0, 35)
            if arm_x > 0:
                glRotatef(-45, 1, 0, 0)
            glColor3f(*avatar_color)
            gluCylinder(gluNewQuadric(), 5, 4, 20, 8, 8)
            glTranslatef(0, 0, 20)
            glColor3f(0.8, 0.6, 0.4)
            gluSphere(gluNewQuadric(), 4, 8, 8)
            glPopMatrix()
        glPushMatrix()
        glTranslatef(0, 0, 52)
        glColor3f(0.9, 0.7, 0.5)
        gluSphere(gluNewQuadric(), 12, 12, 12)
        glTranslatef(0, 0, 10)
        if selected_avatar == 0:
            glColor3f(0.6, 0.5, 0.3)
            gluCylinder(gluNewQuadric(), 15, 12, 5, 12, 4)
            glTranslatef(0, 0, 5)
            gluCylinder(gluNewQuadric(), 20, 18, 1, 16, 4)
        elif selected_avatar == 1:
            glColor3f(0.1, 0.1, 0.4)
            gluSphere(gluNewQuadric(), 13, 10, 8)
            glTranslatef(0, 12, 0)
            glScalef(1.5, 0.1, 1)
            glutSolidCube(15)
        else:
            glColor3f(0.5, 0.3, 0.1)
            gluCylinder(gluNewQuadric(), 12, 10, 6, 12, 4)
            glTranslatef(0, 0, 6)
            gluCylinder(gluNewQuadric(), 25, 22, 1, 20, 4)
        glPopMatrix()
        glPushMatrix()
        glTranslatef(20, -5, 35)
        glRotatef(-20, 1, 0, 0)
        glColor3f(0.1, 0.1, 0.1)
        glScalef(1.5, 1, 1)
        glutSolidCube(8)
        glTranslatef(6, 0, 0)
        glRotatef(90, 0, 1, 0)
        if current_lens == "telephoto":
            glColor3f(0.15, 0.15, 0.15)
            gluCylinder(gluNewQuadric(), 4, 3, 20, 12, 12)
        elif current_lens == "wide_angle":
            glColor3f(0.2, 0.2, 0.2)
            gluCylinder(gluNewQuadric(), 6, 4, 8, 12, 12)
        else:
            glColor3f(0.2, 0.2, 0.2)
            gluCylinder(gluNewQuadric(), 4, 4, 12, 10, 10)
        glColor3f(0.05, 0.05, 0.2)
        if current_lens == "telephoto":
            gluDisk(gluNewQuadric(), 0, 3, 12, 4)
        else:
            gluDisk(gluNewQuadric(), 0, 4, 12, 4)
        glPopMatrix()
        glPushMatrix()
        glTranslatef(0, -18, 35)
        glColor3f(0.3, 0.3, 0.3)
        glScalef(0.8, 1, 1.2)
        glutSolidCube(15)
        glColor3f(0.1, 0.1, 0.1)
        for detail_y in [-8, 0, 8]:
            glPushMatrix()
            glTranslatef(0, detail_y, 8)
            glutSolidCube(3)
            glPopMatrix()
        glPopMatrix()
        glPopMatrix()


def init_targets():
    global targets
    targets=[]
    if current_environment==0:
        target_configs=[("animal","ground"),("animal","tree"),("bird","flying"),("landmark","mystical"),("animal","water")]
    elif current_environment==1:
        target_configs=[("building","skyscraper"),("vehicle","hover"),("building","neon"),("landmark","tech"),("bird","drone")]
    else:
        target_configs=[("cactus","giant"),("animal","desert"),("landmark","ruins"),("cactus","flowering"),("bird","eagle")]
    for i,(target_type,subtype) in enumerate(target_configs):
        if i==0:
            x,y=0,0
        else:
            angle=(i-1)*90+random.uniform(-30,30)
            radius=random.randint(180,320)
            x=radius*math.cos(math.radians(angle))
            y=radius*math.sin(math.radians(angle))
        z=random.randint(50,120) if target_type!="bird" else random.randint(80,200)
        target=Target(x,y,z,target_type,random.randint(25,40))
        target.subtype=subtype
        targets.append(target)

def draw_enhanced_environment():
    glBegin(GL_QUADS)
    tile_size=60
    tiles_per_side=int(GRID_LENGTH/tile_size)
    for i in range(-tiles_per_side//2,tiles_per_side//2):
        for j in range(-tiles_per_side//2,tiles_per_side//2):
            if current_environment==0:
                base_color=(0.1,0.3,0.1) if (i+j)%2==0 else (0.2,0.4,0.2)
                moss_variation=0.05*math.sin(i*0.5)*math.cos(j*0.3)
                glColor3f(base_color[0]+moss_variation,base_color[1]+moss_variation,base_color[2])
            elif current_environment==1:
                if (i+j)%2==0:
                    glColor3f(0.35,0.35,0.4)
                else:
                    glColor3f(0.45,0.45,0.5)
            else:
                sand_r=0.85+0.05*math.sin(i*0.3+j*0.4)
                sand_g=0.75+0.05*math.cos(i*0.2+j*0.5)
                sand_b=0.4+0.03*math.sin(i*0.4+j*0.2)
                glColor3f(sand_r,sand_g,sand_b)
            x1,y1=i*tile_size,j*tile_size
            x2,y2=x1+tile_size,y1+tile_size
            height_var=2*math.sin(i*0.2)*math.cos(j*0.15)
            glVertex3f(x1,y1,height_var)
            glVertex3f(x2,y1,height_var)
            glVertex3f(x2,y2,height_var)
            glVertex3f(x1,y2,height_var)
    glEnd()
    glColor3f(0.25,0.25,0.3)
    wall_height=80
    wall_thickness=20
    for wall_side in range(4):
        glPushMatrix()
        if wall_side==0:
            glTranslatef(0,GRID_LENGTH//2,wall_height//2)
            glScalef(GRID_LENGTH,wall_thickness,wall_height)
        elif wall_side==1:
            glTranslatef(0,-GRID_LENGTH//2,wall_height//2)
            glScalef(GRID_LENGTH,wall_thickness,wall_height)
        elif wall_side==2:
            glTranslatef(GRID_LENGTH//2,0,wall_height//2)
            glScalef(wall_thickness,GRID_LENGTH,wall_height)
        else:
            glTranslatef(-GRID_LENGTH//2,0,wall_height//2)
            glScalef(wall_thickness,GRID_LENGTH,wall_height)
        glutSolidCube(1)
        glPopMatrix()

def process_continuous_input():
    global player_pos,player_angle,camera_angle_h,camera_angle_v,zoom_level
    if game_state!="playing":
        return
    if keys_pressed['w']:
        move_x=movement_speed*math.cos(math.radians(player_angle))
        move_y=movement_speed*math.sin(math.radians(player_angle))
        new_x=player_pos[0]+move_x
        new_y=player_pos[1]+move_y
        max_pos=GRID_LENGTH//2-60
        if abs(new_x)<max_pos:
            player_pos[0]=new_x
        if abs(new_y)<max_pos:
            player_pos[1]=new_y
    if keys_pressed['s']:
        move_x=movement_speed*math.cos(math.radians(player_angle))
        move_y=movement_speed*math.sin(math.radians(player_angle))
        new_x=player_pos[0]-move_x
        new_y=player_pos[1]-move_y
        max_pos=GRID_LENGTH//2-60
        if abs(new_x)<max_pos:
            player_pos[0]=new_x
        if abs(new_y)<max_pos:
            player_pos[1]=new_y
    if keys_pressed['a'] and not cheat_mode:
        player_angle+=rotation_speed
    if keys_pressed['d'] and not cheat_mode:
        player_angle-=rotation_speed
    if keys_pressed['up']:
        camera_angle_v=min(80,camera_angle_v+1.5)
    if keys_pressed['down']:
        camera_angle_v=max(-80,camera_angle_v-1.5)
    if keys_pressed['left']:
        camera_angle_h+=1.8
    if keys_pressed['right']:
        camera_angle_h-=1.8
    if keys_pressed['z']:
        zoom_level=min(5.0,zoom_level+0.05)
    if keys_pressed['x']:
        zoom_level=max(0.3,zoom_level-0.05)

def draw_enhanced_camera_viewfinder():
    glMatrixMode(GL_PROJECTION)
    glPushMatrix()
    glLoadIdentity()
    gluOrtho2D(0,1000,0,800)
    glMatrixMode(GL_MODELVIEW)
    glPushMatrix()
    glLoadIdentity()
    glLineWidth(2)
    glColor3f(0.8,0.8,0.8)
    glBegin(GL_LINES)
    glVertex2f(400,250)
    glVertex2f(400,550)
    glVertex2f(600,250)
    glVertex2f(600,550)
    glVertex2f(350,350)
    glVertex2f(650,350)
    glVertex2f(350,450)
    glVertex2f(650,450)
    glEnd()
    glLineWidth(3)
    if auto_focus_cheat or focus_mode=="manual":
        glColor3f(0.2,1.0,0.2)
    else:
        glColor3f(1.0,1.0,0.2)
    glBegin(GL_LINES)
    glVertex2f(485,400)
    glVertex2f(515,400)
    glVertex2f(500,385)
    glVertex2f(500,415)
    glEnd()
    glLineWidth(4)
    glColor3f(0.9,0.9,0.9)
    corner_size=40
    frame_positions=[(350,550),(650,550),(650,250),(350,250)]
    for i,(fx,fy) in enumerate(frame_positions):
        glBegin(GL_LINES)
        if i==0:
            glVertex2f(fx,fy)
            glVertex2f(fx+corner_size,fy)
            glVertex2f(fx,fy)
            glVertex2f(fx,fy-corner_size)
        elif i==1:
            glVertex2f(fx,fy)
            glVertex2f(fx-corner_size,fy)
            glVertex2f(fx,fy)
            glVertex2f(fx,fy-corner_size)
        elif i==2:
            glVertex2f(fx,fy)
            glVertex2f(fx-corner_size,fy)
            glVertex2f(fx,fy)
            glVertex2f(fx,fy+corner_size)
        else:
            glVertex2f(fx,fy)
            glVertex2f(fx+corner_size,fy)
            glVertex2f(fx,fy)
            glVertex2f(fx,fy+corner_size)
        glEnd()
    glColor3f(0.9,0.9,0.9)
    draw_text(360,580,f"Zoom:{zoom_level:.1f}x")
    draw_text(540,580,f"Lens:{current_lens.title()}")
    if focus_mode=="manual":
        draw_text(360,230,"Manual Focus")
    else:
        draw_text(360,230,"Auto Focus")
    glPopMatrix()
    glMatrixMode(GL_PROJECTION)
    glPopMatrix()
    glMatrixMode(GL_MODELVIEW)

def calculate_enhanced_photo_score(target):
    dx=target.x-player_pos[0]
    dy=target.y-player_pos[1]
    dz=target.z-player_pos[2]
    distance=math.sqrt(dx*dx+dy*dy+dz*dz)
    target_angle_h=math.degrees(math.atan2(dy,dx))
    if target_angle_h<0:
        target_angle_h+=360
    target_angle_v=math.degrees(math.atan2(dz,math.sqrt(dx*dx+dy*dy)))
    current_angle_h=player_angle%360
    if current_angle_h<0:
        current_angle_h+=360
    angle_diff_h=abs(target_angle_h-current_angle_h)
    if angle_diff_h>180:
        angle_diff_h=360-angle_diff_h
    angle_diff_v=abs(target_angle_v-camera_angle_v)
    total_angle_diff=math.sqrt(angle_diff_h**2+(angle_diff_v*0.5)**2)
    if total_angle_diff<=3:
        accuracy=100
    elif total_angle_diff<=8:
        accuracy=95
    elif total_angle_diff<=15:
        accuracy=85
    elif total_angle_diff<=25:
        accuracy=75
    elif total_angle_diff<=40:
        accuracy=60
    else:
        accuracy=35
    optimal_distances={"standard":(120,280),"telephoto":(200,450),"wide_angle":(80,200),"macro":(50,150)}
    dmin, dmax = optimal_distances.get(current_lens, (120, 280))
    if distance < dmin:
        dist_score = max(0, 100 - (dmin - distance) * 0.35)
    elif distance > dmax:
        dist_score = max(0, 100 - (distance - dmax) * 0.25)
    else:
        dist_score = 100

    # small bonus if auto-focus cheat is off (reward manual/normal play)
    focus_bonus = 0 if auto_focus_cheat else 5

    # combine
    score = 0.65 * accuracy + 0.35 * dist_score + focus_bonus
    return int(max(0, min(100, score)))

def keyboardListener(key,x,y):
    global zoom_level,focus_mode,cheat_mode,auto_focus_cheat
    global selected_avatar,game_state,start_time,player_pos,player_angle
    global current_lens,first_person_mode,pause_start_time
    key_char=key.decode('utf-8').lower() if isinstance(key,bytes) else key.lower()
    if key_char in ['w','s','a','d','z','x']:
        keys_pressed[key_char]=True
    if key_char=='q':
        print("Thanks for playing Photo Quest!")
        glutLeaveMainLoop()
        return
    if game_state=="menu":
        if key==b' ':
            game_state="avatar_select"
        elif key_char=='i':
            game_state="instructions"
        elif key_char=='a':
            game_state="avatar_select"
        elif key_char=='g':
            game_state="gallery"
    elif game_state=="instructions":
        if key_char=='m':
            game_state="menu"
        elif key_char=='a':
            game_state="avatar_select"
    elif game_state=="avatar_select":
        if key_char in ['1','2','3']:
            selected_avatar=int(key_char)-1
        elif key==b' ':
            reset_game()
        elif key_char=='m':
            game_state="menu"
    elif game_state=="playing":
        if key_char=='p':
            game_state="paused"
            pause_start_time=time.time()
        elif key_char=='f':
            focus_mode="manual" if focus_mode=="auto" else "auto"
        elif key_char=='l':
            lenses=["standard"]
            if equipment_unlocked["telephoto"]:
                lenses.append("telephoto")
            if equipment_unlocked["wide_angle"]:
                lenses.append("wide_angle")
            if equipment_unlocked["macro"]:
                lenses.append("macro")
            current_idx=lenses.index(current_lens) if current_lens in lenses else 0
            current_lens=lenses[(current_idx+1)%len(lenses)]
        elif key_char=='c':
            cheat_mode=not cheat_mode
            if not cheat_mode:
                auto_focus_cheat=False
        elif key_char=='v':
            if cheat_mode:
                auto_focus_cheat=not auto_focus_cheat
        elif key_char=='i':
            game_state="instructions"
        elif key_char=='t':
            first_person_mode=not first_person_mode
    elif game_state=="paused":
        if key_char=='p':
            game_state="playing"
            if pause_start_time>0:
                pause_duration=time.time()-pause_start_time
                start_time+=pause_duration
        elif key_char=='n':
            cycle_lighting()
        elif key_char=='m':
            game_state="menu"
        elif key_char=='r':
            reset_game()
    elif game_state in ["game_over","victory"]:
        if key_char=='r':
            reset_game()
        elif key_char=='g':
            game_state="gallery"
        elif key_char=='m':
            game_state="menu"
    elif game_state=="gallery":
        if key_char=='m':
            game_state="menu"
        elif key_char=='r':
            reset_game()

def keyboardUpListener(key,x,y):
    key_char=key.decode('utf-8').lower() if isinstance(key,bytes) else key.lower()
    if key_char in keys_pressed:
        keys_pressed[key_char]=False

def specialKeyListener(key,x,y):
    if key==GLUT_KEY_UP:
        keys_pressed['up']=True
    elif key==GLUT_KEY_DOWN:
        keys_pressed['down']=True
    elif key==GLUT_KEY_LEFT:
        keys_pressed['left']=True
    elif key==GLUT_KEY_RIGHT:
        keys_pressed['right']=True

def specialKeyUpListener(key,x,y):
    if key==GLUT_KEY_UP:
        keys_pressed['up']=False
    elif key==GLUT_KEY_DOWN:
        keys_pressed['down']=False
    elif key==GLUT_KEY_LEFT:
        keys_pressed['left']=False
    elif key==GLUT_KEY_RIGHT:
        keys_pressed['right']=False

def mouseListener(button,state,x,y):
    global first_person_mode
    if game_state=="playing":
        if button==GLUT_LEFT_BUTTON and state==GLUT_DOWN:
            take_photo()
        elif button==GLUT_RIGHT_BUTTON and state==GLUT_DOWN:
            first_person_mode=not first_person_mode

def take_photo():
    global shots_remaining,score,camera_shake
    if shots_remaining<=0 or game_state!="playing":
        return
    shots_remaining-=1
    camera_shake=12
    best_score=0
    best_target=None
    for target in targets:
        if not target.captured:
            photo_score=calculate_enhanced_photo_score(target)
            if photo_score>best_score:
                best_score=photo_score
                best_target=target
    if best_target and best_score>=45:
        best_target.captured=True
        score+=best_score
        captured_photos.append({'target':best_target.target_type,'score':best_score,'environment':environments[current_environment],'weather':weather_type,'lighting':lighting_condition,'lens':current_lens,'zoom':zoom_level})
        if best_score>=95 and not equipment_unlocked["telephoto"]:
            equipment_unlocked["telephoto"]=True
        if best_score>=90 and current_level>=2 and not equipment_unlocked["wide_angle"]:
            equipment_unlocked["wide_angle"]=True
        if best_score>=85 and current_level>=3 and not equipment_unlocked["macro"]:
            equipment_unlocked["macro"]=True
    captured_count=len([t for t in targets if t.captured])
    total_possible_score=len(targets)*80
    if captured_count>=4 or all(target.captured for target in targets):
        advance_level()
    elif shots_remaining==0:
        if captured_count>=3 and score>=total_possible_score*0.6:
            advance_level()
        else:
            game_over()

def advance_level():
    global current_level,shots_remaining,current_environment,time_remaining,start_time
    current_level+=1
    if current_level>max_level:
        victory()
        return
    current_environment=(current_environment+1)%3
    shots_remaining=12
    time_remaining=200
    start_time=time.time()
    player_pos[0]=0
    player_pos[1]=0
    player_pos[2]=30
    player_angle=0
    init_targets()
    update_weather()

def setupCamera():
    global fovY,camera_shake
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    base_fov=fovY/zoom_level
    lens_modifiers={"standard":1.0,"telephoto":0.4,"wide_angle":1.6,"macro":0.8}
    effective_fov=base_fov*lens_modifiers.get(current_lens,1.0)
    gluPerspective(effective_fov,1.25,0.1,3000)
    glMatrixMode(GL_MODELVIEW)
    glLoadIdentity()
    shake_x=shake_y=shake_z=0
    if camera_shake>0:
        shake_intensity=camera_shake*0.8
        shake_x=shake_intensity*(random.random()-0.5)
        shake_y=shake_intensity*(random.random()-0.5)
        shake_z=shake_intensity*0.3*(random.random()-0.5)
        camera_shake*=0.88
    if first_person_mode:
        eye_height=55
        eye_x=player_pos[0]+shake_x
        eye_y=player_pos[1]+shake_y
        eye_z=player_pos[2]+eye_height+shake_z
        look_distance=500
        look_x=eye_x+look_distance*math.cos(math.radians(player_angle))
        look_y=eye_y+look_distance*math.sin(math.radians(player_angle))
        look_z=eye_z+look_distance*math.tan(math.radians(camera_angle_v))
        gluLookAt(eye_x,eye_y,eye_z,look_x,look_y,look_z,0,0,1)
    else:
        base_distance=400
        distance=base_distance/(zoom_level*0.5+0.5)
        height=280+camera_angle_v*6
        cam_angle=player_angle+camera_angle_h
        cam_x=player_pos[0]-distance*math.cos(math.radians(cam_angle))+shake_x
        cam_y=player_pos[1]-distance*math.sin(math.radians(cam_angle))+shake_y
        cam_z=height+shake_z
        target_x=player_pos[0]+30*math.cos(math.radians(player_angle))
        target_y=player_pos[1]+30*math.sin(math.radians(player_angle))
        target_z=player_pos[2]+35
        gluLookAt(cam_x,cam_y,cam_z,target_x,target_y,target_z,0,0,1)


def update_game_timer():
    global time_remaining,game_state,start_time
    if game_state=="playing" and start_time>0:
        current_time=time.time()
        elapsed=current_time-start_time
        time_remaining=max(0,200-elapsed)
        if time_remaining<=0:
            captured_count=len([t for t in targets if t.captured])
            if captured_count>=2:
                time_remaining=60
                start_time=time.time()
            else:
                game_over()

def update_targets():
    if game_state!="playing":
        return
    update_cheat_mode()
    for target in targets:
        target.update()
        boundary=GRID_LENGTH//2-100
        if abs(target.x)>boundary:
            if hasattr(target,'direction'):
                target.direction=180-target.direction
            target.x=max(-boundary,min(boundary,target.x))
        if abs(target.y)>boundary:
            if hasattr(target,'direction'):
                target.direction=-target.direction
            target.y=max(-boundary,min(boundary,target.y))

def update_cheat_mode():
    global cheat_rotation,player_angle
    if cheat_mode and game_state=="playing":
        nearest_target=None
        nearest_distance=float('inf')
        for target in targets:
            if not target.captured:
                dx=target.x-player_pos[0]
                dy=target.y-player_pos[1]
                distance=math.sqrt(dx*dx+dy*dy)
                if distance<nearest_distance:
                    nearest_distance=distance
                    nearest_target=target
        if nearest_target:
            dx=nearest_target.x-player_pos[0]
            dy=nearest_target.y-player_pos[1]
            target_angle=math.degrees(math.atan2(dy,dx))
            angle_diff=target_angle-player_angle
            while angle_diff>180:angle_diff-=360
            while angle_diff<-180:angle_diff+=360
            if abs(angle_diff)>2:player_angle+=4*(1 if angle_diff>0 else -1)
            if abs(angle_diff)<=8 and nearest_distance<350 and shots_remaining>0:
                if int(time.time()*2)%2==0:take_photo()

def reset_game():
    global game_state,current_level,shots_remaining,score,current_environment
    global time_remaining,captured_photos,start_time,player_pos,player_angle
    global cheat_mode,auto_focus_cheat,first_person_mode,zoom_level,camera_angle_h,camera_angle_v
    game_state="playing"
    current_level=1
    current_environment=0
    shots_remaining=12
    score=0
    time_remaining=200
    start_time=time.time()
    captured_photos=[]
    player_pos=[0,0,30]
    player_angle=0
    camera_angle_h=0
    camera_angle_v=0
    cheat_mode=False
    auto_focus_cheat=False
    first_person_mode=False
    zoom_level=1.0
    for key in keys_pressed:keys_pressed[key]=False
    init_targets()
    update_weather()

def update_weather():
    global weather_type,lighting_condition
    if current_environment==0:
        weather_options=["clear","rain","fog"]
        weather_weights=[0.4,0.4,0.2]
    elif current_environment==1:
        weather_options=["clear","fog","rain","snow"]
        weather_weights=[0.4,0.25,0.25,0.1]
    else:
        weather_options=["clear","sandstorm"]
        weather_weights=[0.7,0.3]
    weather_type=random.choices(weather_options,weights=weather_weights)[0]
    lighting_options=["day","golden_hour","dawn","dusk","night"]
    lighting_weights=[0.4,0.25,0.15,0.15,0.05]
    lighting_condition=random.choices(lighting_options,weights=lighting_weights)[0]
def cycle_lighting():
    global lighting_condition
    choices = ["day", "golden_hour", "dawn", "dusk", "night"]
    try:
        i = choices.index(lighting_condition)
    except ValueError:
        i = 0
    lighting_condition = choices[(i + 1) % len(choices)]

def draw_enhanced_hud():
    glColor3f(1,1,1)
    draw_text(10,770,f"Environment:{environments[current_environment]}")
    avatar_name=avatar_types[selected_avatar].split()[0]
    glColor3f(*avatar_colors[selected_avatar])
    draw_text(10,745,f"Photographer:{avatar_name}")
    if shots_remaining>8:glColor3f(0.4,1,0.4)
    elif shots_remaining>4:glColor3f(1,1,0.4)
    else:glColor3f(1,0.4,0.4)
    draw_text(10,720,f"Shots:{shots_remaining}/12")
    glColor3f(0.7,1,0.7)
    draw_text(10,695,f"Score:{score}")
    if captured_photos:
        avg_score=score/len(captured_photos)
        if avg_score>=85:glColor3f(1,1,0.3)
        elif avg_score>=70:glColor3f(0.8,1,0.8)
        else:glColor3f(1,0.8,0.8)
        draw_text(120,695,f"(Avg:{avg_score:.0f}%)")
    minutes=int(time_remaining//60)
    seconds=int(time_remaining%60)
    if time_remaining>120:glColor3f(0.4,1,0.4)
    elif time_remaining>60:glColor3f(1,1,0.4)
    else:glColor3f(1,0.4,0.4)
    draw_text(10,670,f"Time:{minutes:02d}:{seconds:02d}")
    glColor3f(1,1,1)
    draw_text(10,645,f"Level:{current_level}/{max_level}")
    captured_count=len([t for t in targets if t.captured])
    progress=captured_count/len(targets)
    glColor3f(0.3,0.3,0.3)
    glBegin(GL_QUADS)
    glVertex2f(10,615)
    glVertex2f(160,615)
    glVertex2f(160,625)
    glVertex2f(10,625)
    glEnd()
    if progress>0.8:glColor3f(0.2,1,0.2)
    elif progress>0.6:glColor3f(1,1,0.2)
    else:glColor3f(1,0.4,0.4)
    glBegin(GL_QUADS)
    glVertex2f(10,615)
    glVertex2f(10+150*progress,615)
    glVertex2f(10+150*progress,625)
    glVertex2f(10,625)
    glEnd()
    glColor3f(0.4,0.8,1)
    draw_text(10,600,f"Targets:{captured_count}/{len(targets)}")
    glColor3f(0.7,1,0.7)
    draw_text(750,770,f"Zoom:{zoom_level:.1f}x")
    draw_text(750,745,f"Focus:{focus_mode.title()}")
    draw_text(750,720,f"Lens:{current_lens.title()}")
    if first_person_mode:glColor3f(0.4,1,1);draw_text(750,695,"First Person View")
    else:glColor3f(1,0.7,0.7);draw_text(750,695,"Third Person View")
    if cheat_mode:
        glColor3f(1,0.2,0.2)
        draw_text(300,80,"CHEAT MODE: AUTO-AIM ACTIVE")
        if auto_focus_cheat:draw_text(320,55,"AUTO FOCUS ENABLED")
    glColor3f(0.6,0.6,0.6)
    draw_text(10,40,"WASD=Move|Arrows=Camera|Click=Photo|T=View|P=Pause|Q=Quit")
    draw_text(10,20,"F=Focus|L=Lens|Z/X=Zoom|C=Cheat|I=Help")

def draw_enhanced_menu():
    global menu_animation
    menu_animation+=0.03
    title_y=680+12*math.sin(menu_animation*1.5)
    for i,char in enumerate("PHOTO QUEST"):
        char_offset=8*math.sin(menu_animation*3+i*0.3)
        color_cycle=0.7+0.3*math.sin(menu_animation*2+i*0.5)
        glColor3f(color_cycle,0.8,1.0)
        draw_text(250+i*35,title_y+char_offset,char)
    glColor3f(0.8,1,0.8)
    subtitle_y=630+6*math.sin(menu_animation*2)
    draw_text(350,subtitle_y,"THE PERFECT SHOT")
    glColor3f(1,1,1)
    draw_text(300,580,"Master photography across mystical realms")
    draw_text(320,550,"Choose your avatar, explore environments")
    draw_text(340,520,"Capture the perfect shots to advance")
    menu_options=[("Press 'I' for Instructions",(1,1,0.6)),("Press 'A' for Avatar Selection",(0.6,1,1)),("Press 'G' for Photo Gallery",(1,0.6,1)),("Press SPACE to Begin Adventure!",(0.8,1,0.4))]
    for i,(option_text,color) in enumerate(menu_options):
        pulse=0.7+0.3*math.sin(menu_animation*4+i*0.8)
        glColor3f(color[0]*pulse,color[1]*pulse,color[2]*pulse)
        option_y=420-i*45
        draw_text(320,option_y,option_text)
    preview_offset=25*math.cos(menu_animation*1.2)
    glColor3f(0.7,0.9,1)
    draw_text(250+preview_offset,180,f"Next Adventure:{environments[0]}")
    draw_text(280+preview_offset,155,environment_descriptions[0])
    glColor3f(0.5,0.5,0.5)
    draw_text(10,10,"Photo Quest - Press Q to Quit")

def draw_enhanced_avatar_selection():
    draw_text(320,740,"CHOOSE YOUR PHOTOGRAPHY SPECIALIST")
    for i in range(3):
        y_base=620-i*150
        if i==selected_avatar:
            glow=0.8+0.2*math.sin(menu_animation*4)
            glColor3f(1,1,0.2)
            glLineWidth(4)
            glBegin(GL_LINE_LOOP)
            border_expand=5*math.sin(menu_animation*6)
            glVertex2f(60-border_expand,y_base+50)
            glVertex2f(680+border_expand,y_base+50)
            glVertex2f(680+border_expand,y_base-80)
            glVertex2f(60-border_expand,y_base-80)
            glEnd()
            glColor3f(glow,glow,0.4)
            draw_text(80,y_base+60,">>> SELECTED PHOTOGRAPHER <<<")
        glColor3f(*avatar_colors[i])
        glBegin(GL_QUADS)
        glVertex2f(80,y_base+20)
        glVertex2f(150,y_base+20)
        glVertex2f(150,y_base-20)
        glVertex2f(80,y_base-20)
        glEnd()
        glColor3f(0.1,0.1,0.1)
        glBegin(GL_QUADS)
        glVertex2f(120,y_base+5)
        glVertex2f(140,y_base+5)
        glVertex2f(140,y_base-5)
        glVertex2f(120,y_base-5)
        glEnd()
        glColor3f(1,1,1)
        draw_text(170,y_base+5,f"{i+1}. {avatar_types[i]}")
        glColor3f(0.8,0.8,0.8)
        draw_text(170,y_base-20,avatar_descriptions[i])
        specializations=["Excels at: Wildlife tracking, Stealth movement, Nature composition","Excels at: Architecture framing, Urban lighting, Street scenes","Excels at: Scenic composition, Weather adaptation, Landmark focus"]
        glColor3f(0.6,0.8,0.6)
        draw_text(170,y_base-45,specializations[i])
    nav_glow=0.8+0.2*math.sin(menu_animation*5)
    glColor3f(nav_glow,0.8,0.4)
    draw_text(200,120,"Press 1/2/3 to select your specialist")
    draw_text(280,90,"Press SPACE to begin your journey")
    draw_text(320,60,"Press M for Main Menu|Q to Quit")

def draw_enhanced_gallery():
    draw_text(380,750,"PROFESSIONAL PORTFOLIO")
    if not captured_photos:
        glColor3f(0.8,0.8,1)
        draw_text(280,400,"Your portfolio awaits your first masterpiece!")
        draw_text(250,370,"Complete photography missions to build your collection")
        glColor3f(0.6,0.6,0.6)
        draw_text(200,320,"Gallery will showcase:")
        draw_text(220,295,"• Photo quality ratings and technical details")
        draw_text(220,270,"• Environmental conditions during capture")
        draw_text(220,245,"• Equipment used and camera settings")
        draw_text(220,220,"• Professional photographer ranking")
    else:
        total_photos=len(captured_photos)
        total_score=sum(photo['score'] for photo in captured_photos)
        avg_score=total_score/total_photos
        glColor3f(0.7,1,0.7)
        draw_text(50,700,f"Portfolio Summary:{total_photos} Photos|Average Score:{avg_score:.1f}%")
        if avg_score>=90:glColor3f(1,1,0.2);rating="★★★ MASTER PHOTOGRAPHER ★★★"
        elif avg_score>=80:glColor3f(0.9,0.9,1);rating="★★ PROFESSIONAL PHOTOGRAPHER ★★"
        elif avg_score>=70:glColor3f(0.8,1,0.8);rating="★ SKILLED PHOTOGRAPHER ★"
        else:glColor3f(1,0.8,0.8);rating="AMATEUR PHOTOGRAPHER"
        draw_text(250,670,rating)
        y_pos=630
        for i,photo in enumerate(captured_photos):
            if y_pos<180:
                remaining=len(captured_photos)-i
                glColor3f(0.6,0.6,0.6)
                draw_text(50,y_pos,f"... and {remaining} more photos")
                break
            if photo['score']>=90:glColor3f(1,1,0.2);medal="★★★"
            elif photo['score']>=80:glColor3f(0.9,0.9,0.9);medal="★★"
            elif photo['score']>=70:glColor3f(0.8,0.5,0.2);medal="★"
            else:glColor3f(1,1,1);medal=""
            draw_text(50,y_pos,f"{i+1}.{photo['environment']}-{photo['target'].title()} {medal}")
            draw_text(400,y_pos,f"{photo['score']}%")
            glColor3f(0.7,0.7,0.7)
            conditions=f"{photo['lens'].title()} lens"
            if photo['zoom']!=1.0:conditions+=f",{photo['zoom']:.1f}x zoom"
            draw_text(480,y_pos,conditions)
            glColor3f(0.6,0.8,0.8)
            env_conditions=photo['weather'].title()
            if photo['lighting']!="day":env_conditions+=f",{photo['lighting'].replace('_',' ').title()}"
            draw_text(50,y_pos-15,env_conditions)
            y_pos-=45
    glColor3f(1,0.8,0.4)
    draw_text(250,80,"Press M for Menu|Press R to Start New Adventure|Q to Quit")



def draw_paused():
    glColor3f(0.2,0.2,0.2)
    glBegin(GL_QUADS)
    glVertex2f(0,0)
    glVertex2f(1000,0)
    glVertex2f(1000,800)
    glVertex2f(0,800)
    glEnd()
    pulse=0.8+0.2*math.sin(menu_animation*6)
    glColor3f(pulse,pulse,0.4)
    draw_text(420,450,"GAME PAUSED")
    glColor3f(1,1,1)
    draw_text(350,400,"Press P to Resume")
    draw_text(340,370,"Press M for Main Menu")
    draw_text(350,340,"Press R to Restart")
    draw_text(350,310,"Press N to Change Lighting")
    draw_text(380,280,"Press Q to Quit")
    glColor3f(0.8,0.8,0.8)
    draw_text(300,220,f"Current Level:{current_level}")
    draw_text(320,190,f"Score:{score}")
    draw_text(290,160,f"Photos Taken:{len(captured_photos)}")
    colors={"day":(1,1,0.8),"golden_hour":(1,1,0.4),"dawn":(1,0.8,0.6),"dusk":(0.9,0.6,0.8),"night":(0.6,0.6,1)}
    glColor3f(*colors.get(lighting_condition,(1,1,1)))
    draw_text(280,130,f"Current Lighting:{lighting_condition.replace('_',' ').title()}")

def idle():
    global menu_animation,target_animation,environment_animation
    menu_animation+=0.02
    target_animation+=0.03
    environment_animation+=0.015
    process_continuous_input()
    update_game_timer()
    update_targets()
    update_camera_position()
    glutPostRedisplay()

def update_camera_position():
    global camera_shake
    if camera_shake>0:
        camera_shake*=0.85
        if camera_shake<0.1:camera_shake=0

def showScreen():
    glClear(GL_COLOR_BUFFER_BIT|GL_DEPTH_BUFFER_BIT)
    glLoadIdentity()
    glViewport(0,0,1000,800)
    if game_state=="playing":
        if lighting_condition=="night":glClearColor(0.02,0.02,0.15,1)
        elif lighting_condition=="golden_hour":glClearColor(1,0.8,0.4,1)
        elif lighting_condition=="dawn":glClearColor(0.9,0.7,0.6,1)
        elif lighting_condition=="dusk":glClearColor(0.7,0.4,0.6,1)
        else:glClearColor(0.5,0.7,1,1)
    else:
        bg=0.05+0.02*math.sin(menu_animation)
        glClearColor(bg,bg+0.05,bg+0.15,1)
    if game_state=="menu":draw_enhanced_menu()
    elif game_state=="instructions":draw_instructions()
    elif game_state=="avatar_select":draw_enhanced_avatar_selection()
    elif game_state=="playing":
        setupCamera()
        draw_enhanced_environment()
        if not first_person_mode:draw_enhanced_player()
        for t in targets:t.draw()
        if first_person_mode:draw_enhanced_camera_viewfinder()
        draw_enhanced_hud()
    elif game_state=="paused":
        setupCamera()
        glColor3f(0.3,0.3,0.3)
        draw_enhanced_environment()
        if not first_person_mode:draw_enhanced_player()
        for t in targets:t.draw()
        draw_paused()
    elif game_state=="game_over":draw_game_over()
    elif game_state=="victory":draw_victory()
    elif game_state=="gallery":draw_enhanced_gallery()
    glutSwapBuffers()

def draw_text(x,y,text,font=GLUT_BITMAP_HELVETICA_18):
    glMatrixMode(GL_PROJECTION)
    glPushMatrix()
    glLoadIdentity()
    gluOrtho2D(0,1000,0,800)
    glMatrixMode(GL_MODELVIEW)
    glPushMatrix()
    glLoadIdentity()
    glRasterPos2f(x,y)
    for c in text:glutBitmapCharacter(font,ord(c))
    glPopMatrix()
    glMatrixMode(GL_PROJECTION)
    glPopMatrix()
    glMatrixMode(GL_MODELVIEW)

def game_over():global game_state;game_state="game_over"
def victory():global game_state;game_state="victory"

def draw_game_over():
    glColor3f(1,0.4,0.4);draw_text(350,600,"MISSION INCOMPLETE")
    glColor3f(1,1,1)
    draw_text(320,540,f"Final Score:{score}")
    draw_text(270,510,f"Photos Captured:{len(captured_photos)}")
    draw_text(290,480,f"Level Reached:{current_level}")
    glColor3f(0.8,1,0.8);draw_text(320,440,"Performance Analysis:")
    if len(captured_photos)==0:
        glColor3f(1,0.6,0.6)
        draw_text(200,410,"No photos captured - practice aiming with the crosshair!")
        draw_text(230,385,"Try using cheat mode (C) to learn targeting")
    elif len(captured_photos)<3:
        glColor3f(1,0.8,0.6)
        draw_text(220,410,"Good start! Try capturing more targets per level")
        draw_text(260,385,"Use different lenses and zoom for better shots")
    else:
        avg=score/len(captured_photos)
        if avg<65:glColor3f(1,1,0.6);draw_text(180,410,"Good quantity! Focus on accuracy and composition");draw_text(210,385,"Try manual focus and optimal zoom levels")
        else:glColor3f(0.6,1,0.6);draw_text(280,410,"Excellent photography skills!");draw_text(300,385,"Keep practicing for mastery")
    glColor3f(0.8,1,0.8)
    draw_text(320,320,"Press R to Try Again")
    draw_text(310,290,"Press G for Photo Gallery")
    draw_text(320,260,"Press M for Main Menu")
    draw_text(360,230,"Press Q to Quit")

def draw_victory():
    global menu_animation
    y=600+15*math.sin(menu_animation*2.5)
    colors=[(1,0.2,0.2),(1,0.8,0.2),(1,1,0.2),(0.2,1,0.2),(0.2,0.2,1),(0.8,0.2,1),(1,0.2,0.8)]
    text="PHOTOGRAPHY MASTER!"
    for i,c in enumerate(text):
        clr=colors[i%len(colors)]
        pulse=0.8+0.2*math.sin(menu_animation*4+i*0.2)
        glColor3f(clr[0]*pulse,clr[1]*pulse,clr[2]*pulse)
        offset=8*math.sin(menu_animation*6+i*0.4)
        draw_text(280+i*25,y+offset,c)
    glColor3f(0.4,1,0.4)
    draw_text(200,520,"All environments conquered! You are a true professional!")
    glColor3f(1,1,1)
    draw_text(320,480,f"Total Score:{score}")
    draw_text(300,450,f"Photos Taken:{len(captured_photos)}")
    if captured_photos:
        avg=score/len(captured_photos)
        perfect=len([p for p in captured_photos if p['score']>=95])
        excellent=len([p for p in captured_photos if p['score']>=85])
        glColor3f(0.8,1,0.8)
        draw_text(280,410,f"Average Quality:{avg:.1f}%")
        draw_text(300,385,f"Perfect Shots:{perfect}")
        draw_text(290,360,f"Excellent Shots:{excellent}")
        if avg>=88 and perfect>=3:
            glow=0.9+0.1*math.sin(menu_animation*8)
            glColor3f(glow,glow,0.4)
            draw_text(250,320,"✓ CERTIFIED MASTER PHOTOGRAPHER ✓")
    glColor3f(0.8,0.8,1)
    draw_text(300,250,"Press R for New Adventure")
    draw_text(280,220,"Press G for Complete Gallery")
    draw_text(320,190,"Press M for Main Menu")
    draw_text(360,160,"Press Q to Quit")



def draw_instructions():
    draw_text(350,750,"PHOTO QUEST - COMPLETE GUIDE")
    y=700
    glColor3f(1,1,0.3);draw_text(50,y,"PHOTOGRAPHER MOVEMENT:");y-=25
    glColor3f(1,1,1)
    draw_text(70,y,"W/S - Move Forward/Backward (Smooth movement)");y-=20
    draw_text(70,y,"A/D - Rotate Left/Right (Continuous rotation)");y-=20
    draw_text(70,y,"Arrow Keys - Adjust camera angle and height");y-=30
    glColor3f(1,1,0.3);draw_text(50,y,"PROFESSIONAL CAMERA SYSTEM:");y-=25
    glColor3f(1,1,1)
    draw_text(70,y,"Left Click - Capture Photo (12 shots per level)");y-=20
    draw_text(70,y,"Right Click / T - Toggle First/Third Person View");y-=20
    draw_text(70,y,"Z/X - Zoom In/Out (Hold for smooth zoom)");y-=20
    draw_text(70,y,"F - Toggle Auto/Manual Focus Mode");y-=20
    draw_text(70,y,"L - Switch Camera Lens (Unlock with high scores)");y-=30
    glColor3f(1,1,0.3);draw_text(50,y,"GAME CONTROLS:");y-=25
    glColor3f(1,1,1)
    draw_text(70,y,"P - Pause/Unpause Game");y-=20
    draw_text(70,y,"Q - Quit Game (works anywhere)");y-=20
    draw_text(70,y,"I - Instructions (during gameplay)");y-=30
    glColor3f(1,1,0.3);draw_text(50,y,"PROFESSIONAL EQUIPMENT:");y-=25
    glColor3f(0.8,1,0.8)
    draw_text(70,y,"• Standard Lens - Balanced for all situations");y-=18
    draw_text(70,y,"• Telephoto Lens - Long distance shots (Unlock: 95%+ score)");y-=18
    draw_text(70,y,"• Wide Angle Lens - Close-up scenes (Unlock: Level 2, 90%+)");y-=18
    draw_text(70,y,"• Macro Lens - Detailed close-ups (Unlock: Level 3, 85%+)");y-=25
    glColor3f(1,0.8,0.3);draw_text(50,y,"TRAINING ASSISTANCE:");y-=25
    glColor3f(1,1,1)
    draw_text(70,y,"C - Toggle Auto-Aim Training Mode");y-=18
    draw_text(70,y,"V - Auto Focus (Training mode only)");y-=30
    glColor3f(1,0.7,0.4);draw_text(200,y,"Press M for Menu | Press A for Avatar Selection | Q to Quit")

def main():
    print("=== PHOTO QUEST: THE PERFECT SHOT ===")
    print("Loading enhanced photography simulator...")
    print("Controls: WASD=Move, P=Pause, Q=Quit, T=Toggle View")
    print("Use 'I' in-game for complete instructions!")
    glutInit();glutInitDisplayMode(GLUT_DOUBLE|GLUT_RGB|GLUT_DEPTH)
    glutInitWindowSize(1000,800);glutInitWindowPosition(100,100)
    glutCreateWindow(b"Photo Quest: The Perfect Shot")
    init_targets();update_weather()
    glutDisplayFunc(showScreen)
    glutKeyboardFunc(keyboardListener);glutKeyboardUpFunc(keyboardUpListener)
    glutSpecialFunc(specialKeyListener);glutSpecialUpFunc(specialKeyUpListener)
    glutMouseFunc(mouseListener);glutIdleFunc(idle)
    print("Game initialized successfully!")
    print("Choose your photography specialist and begin your adventure!")
    glutMainLoop()

if __name__=="__main__":main()