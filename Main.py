# main.py
from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.scrollview import ScrollView
from kivy.uix.textinput import TextInput
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.garden.matplotlib.backend_kivyagg import FigureCanvasKivyAgg
import matplotlib.pyplot as plt

# Constants
BOM = 2563.7
MAC_LENGTH = 1.839
ENVELOPE_MAC = [18, 18, 22.5, 31, 31, 18]
ENVELOPE_MASS = [2400, 3000, 3680, 3680, 2400, 2400]
PAX_ARMS = [-0.707, 0.106, 0.919, 1.732, 2.545]

class MBApp(App):
    def build(self):
        root = BoxLayout(orientation="vertical")
        scroll = ScrollView(size_hint=(1, 0.7))
        inputs = BoxLayout(orientation="vertical", size_hint_y=None)
        inputs.bind(minimum_height=inputs.setter("height"))

        self.fields = {}
        def add_field(label, default="0"):
            ti = TextInput(hint_text=label, text=default, input_filter="int",
                           size_hint_y=None, height=60)
            inputs.add_widget(ti)
            self.fields[label] = ti

        add_field("Second Pilot (kg)")
        for i in range(1, 6):
            add_field(f"Pax Row {i} (kg)")
        add_field("Forward Baggage (kg)")
        add_field("Rear Baggage (kg)")
        add_field("Ramp Fuel (kg)")
        add_field("Trip Fuel (kg)")
        add_field("TKS (kg)")

        scroll.add_widget(inputs)
        root.add_widget(scroll)

        btn = Button(text="CALCULATE", size_hint_y=None, height=60)
        btn.bind(on_press=self.calculate)
        root.add_widget(btn)

        self.output = Label(text="", size_hint_y=None, height=120)
        root.add_widget(self.output)

        self.plot_box = BoxLayout(size_hint_y=0.7)
        root.add_widget(self.plot_box)

        return root

    def calculate(self, _):
        try:
            sp = int(self.fields["Second Pilot (kg)"].text or 0)
            pax = [int(self.fields[f"Pax Row {i} (kg)"].text or 0) for i in range(1, 6)]
            fwd = int(self.fields["Forward Baggage (kg)"].text or 0)
            aft = int(self.fields["Rear Baggage (kg)"].text or 0)
            ramp = int(self.fields["Ramp Fuel (kg)"].text or 0)
            trip = int(self.fields["Trip Fuel (kg)"].text or 0)
            tks = int(self.fields["TKS (kg)"].text or 0)

            # Safety checks
            if ramp > 540: raise ValueError("Ramp fuel exceeds 540 kg")
            if tks > 60: raise ValueError("TKS exceeds 60 kg")
            if trip > ramp: raise ValueError("Trip fuel exceeds ramp fuel")

            # ARMS
            fuel_arm = 0.787
            sp_arm = -1.739
            fwd_arm = -3.345
            aft_arm = 3.539
            tks_arm = 1.495
            bom_arm = 0.389

            # MOMENTS
            bom_mom = BOM * bom_arm
            sp_mom = sp * sp_arm
            pax_moms = [w*a for w,a in zip(pax, PAX_ARMS)]
            fwd_mom = fwd*fwd_arm
            aft_mom = aft*aft_arm
            tks_mom = tks*tks_arm
            ramp_fuel_mom = ramp*fuel_arm
            trip_fuel_mom = trip*fuel_arm

            # ZFM
            zfm_mass = BOM + sp + sum(pax) + fwd + aft + tks
            zfm_mom = bom_mom + sp_mom + sum(pax_moms) + fwd_mom + aft_mom + tks_mom
            zfm_mac = (zfm_mom/zfm_mass)*100/MAC_LENGTH

            # RAMP
            ramp_mass = zfm_mass + ramp
            ramp_mom = zfm_mom + ramp_fuel_mom
            ramp_mac = (ramp_mom/ramp_mass)*100/MAC_LENGTH

            # LANDING
            landing_mass = ramp_mass - trip
            landing_mom = ramp_mom - trip_fuel_mom
            landing_mac = (landing_mom/landing_mass)*100/MAC_LENGTH

            self.output.text = (
                f"ZFM: {zfm_mass:.1f} kg @ {zfm_mac:.2f}% MAC\n"
                f"Ramp: {ramp_mass:.1f} kg @ {ramp_mac:.2f}% MAC\n"
                f"Landing: {landing_mass:.1f} kg @ {landing_mac:.2f}% MAC"
            )

            self.draw_plot(zfm_mac, zfm_mass, ramp_mac, ramp_mass, landing_mac, landing_mass)

        except Exception as e:
            self.output.text = f"ERROR: {e}"

    def draw_plot(self, z_mac, z_mass, r_mac, r_mass, l_mac, l_mass):
        self.plot_box.clear_widgets()
        fig, ax = plt.subplots()
        ax.plot(ENVELOPE_MAC, ENVELOPE_MASS, "k-")
        ax.fill(ENVELOPE_MAC, ENVELOPE_MASS, alpha=0.1)
        ax.plot(z_mac, z_mass, "bo", label="ZFM")
        ax.plot(r_mac, r_mass, "go", label="Ramp")
        ax.plot(l_mac, l_mass, "ro", label="Landing")
        ax.set_xlabel("CG (% MAC)")
        ax.set_ylabel("Mass (kg)")
        ax.grid(True)
        ax.legend()
        self.plot_box.add_widget(FigureCanvasKivyAgg(fig))

if __name__ == "__main__":
    MBApp().run()
