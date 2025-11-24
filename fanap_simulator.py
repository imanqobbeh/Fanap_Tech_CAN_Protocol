import time
import random
import can
from can import Message

class FanapTechSimulator:
    def __init__(self):
        # Create virtual CAN bus
        self.bus = can.interface.Bus(bustype='socketcan', channel='vcan0', bitrate=500000)
        
        # Initial states
        self.vehspeed = 0
        self.reverse_gear = 0
        self.illumination = 0
        self.swc_buttons = 0
        self.speed_direction = 1  # 1 for increasing, -1 for decreasing
        
    def simulate_vehspeed(self):
        """Simulate vehicle speed"""
        # Change speed between 0 and 120 km/h
        if self.vehspeed >= 120:
            self.speed_direction = -1
        elif self.vehspeed <= 0:
            self.speed_direction = 1
            
        self.vehspeed += self.speed_direction * random.uniform(0.5, 2.0)
        self.vehspeed = max(0, min(120, self.vehspeed))
        
        # Encode speed (multiply by 100 for 0.01 precision)
        speed_encoded = int(self.vehspeed * 100)
        data = [0x00] * 8
        data[0] = (speed_encoded >> 8) & 0xFF  # High byte
        data[1] = speed_encoded & 0xFF         # Low byte
        
        msg = Message(arbitration_id=100, data=data, is_extended_id=False)
        self.bus.send(msg)
        print(f"Vehspeed: {self.vehspeed:.2f} km/h")
        
    def simulate_gear(self):
        """Simulate reverse gear"""
        # Randomly change reverse gear state
        if random.random() < 0.1:  # 10% chance to change
            self.reverse_gear = 1 - self.reverse_gear
            
        data = [0x00] * 8
        if self.reverse_gear:
            data[2] = 0x01  # Bit at position 16
            
        msg = Message(arbitration_id=101, data=data, is_extended_id=False)
        self.bus.send(msg)
        print(f"ReverseGear: {'ON' if self.reverse_gear else 'OFF'}")
        
    def simulate_illumination(self):
        """Simulate illumination"""
        # Gradually change illumination
        change = random.randint(-10, 10)
        self.illumination = max(0, min(255, self.illumination + change))
        
        data = [0x00] * 8
        data[3] = self.illumination  # Byte at position 24
        
        msg = Message(arbitration_id=102, data=data, is_extended_id=False)
        self.bus.send(msg)
        print(f"Illumination: {self.illumination}")
        
    def simulate_swc_buttons(self):
        """Simulate Steering Wheel Control buttons"""
        # Increase the chance of pressing an active button to 30%
        if random.random() < 0.30:  
            # Select a random button from 1 ("Volume up") to 7 ("Mode")
            self.swc_buttons = random.randint(1, 7)
        else:
            # Default to "No button" (0)
            self.swc_buttons = 0  
            
        data = [0x00] * 8
        data[0] = self.swc_buttons
        
        button_names = {
            0: "NO_BUTTON", 1: "VOLUME_UP", 2: "VOLUME_DOWN", 
            3: "SOURCE", 4: "CALL_ACCEPT", 5: "CALL_REJECT",
            6: "VOICE_COMMAND", 7: "MODE"
        }
        
        msg = Message(arbitration_id=103, data=data, is_extended_id=False)
        self.bus.send(msg)
        print(f"SWC_Button: {button_names[self.swc_buttons]}")
		
    def run_simulation(self):
        """Run main simulation"""
        print("CAN simulation started...")
        print("=" * 50)
        
        try:
            while True:
                print(f"\n--- Cycle at {time.strftime('%H:%M:%S')} ---")
                
                self.simulate_vehspeed()
                self.simulate_gear()
                self.simulate_illumination()
                self.simulate_swc_buttons()
                
                time.sleep(2)  # 2-second delay between cycles
                
        except KeyboardInterrupt:
            print("\nSimulation stopped")
        finally:
            self.bus.shutdown()

if __name__ == "__main__":
    simulator = FanapTechSimulator()
    simulator.run_simulation()
