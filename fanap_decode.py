import can
import cantools

class FanapTechDecoder:
    def __init__(self, dbc_file='fanap_tech.dbc'):
        # Loading the DBC database
        self.db = cantools.database.load_file(dbc_file)
        
        # Connecting to the virtual bus
        self.bus = can.interface.Bus(bustype='socketcan', channel='vcan0', bitrate=500000)
        
        # Dictionary for storing the latest values
        self.last_values = {
            'Vehspeed': None,
            'ReverseGear': None,
            'Illumination': None,
            'SWC_Buttons': None
        }
        
    def decode_message(self, msg):
        """Decoding the CAN message"""
        try:
            decoded_data = self.db.decode_message(msg.arbitration_id, msg.data)
            
            # به‌روزرسانی مقادیر
            for key, value in decoded_data.items():
                if key in self.last_values:
                    self.last_values[key] = value
                    
            self.display_current_values()
            
        except Exception as e:
            # Ignore the message if it cannot be decoded
            pass
            
    def display_current_values(self):
        """Displaying the current values"""
        print("\n" + "=" * 40)
        print("Current system status:")
        print("=" * 40)
        
        # Display speed
        if self.last_values['Vehspeed'] is not None:
            print(f"Vehicle speed: {self.last_values['Vehspeed']:.2f} km/h")
        
        # Display reverse gear
        if self.last_values['ReverseGear'] is not None:
            status = "Active" if self.last_values['ReverseGear'] else "Inactive"
            print(f"Reverse gear: {status}")
        
        # Display brightness
        if self.last_values['Illumination'] is not None:
            print(f"Brightness level: {self.last_values['Illumination']}")
        
        # Display steering wheel buttons
        if self.last_values['SWC_Buttons'] is not None:
            # FIX: Use .value to get the integer from the NamedSignalValue object
            button_value = self.last_values['SWC_Buttons'].value
            button_names = {
                0: "No button",
                1: "Volume up",
                2: "Volume down", 
                3: "Source",
                4: "Accept call",
                5: "Reject call",
                6: "Voice command",
                7: "Mode"
            }
            print(f"Steering wheel button: {button_names.get(button_value, 'Unknown')}")
        
        print("=" * 40)
        
    def start_decoding(self):
        """Start listening to CAN messages"""
        print("CAN decoder started...")
        print("Listening to messages...")
        
        try:
            while True:
                # Receive message (blocking)
                msg = self.bus.recv(timeout=1.0)
                
                if msg is not None:
                    self.decode_message(msg)
                    
        except KeyboardInterrupt:
            print("\nDecoder stopped")
        finally:
            self.bus.shutdown()

if __name__ == "__main__":
    decoder = FanapTechDecoder()
    decoder.start_decoding()
