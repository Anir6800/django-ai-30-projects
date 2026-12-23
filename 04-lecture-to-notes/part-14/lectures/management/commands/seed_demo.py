"""Adds sample subjects and lectures. Safe to run many times."""
from django.core.management.base import BaseCommand

from lectures.models import Lecture, Subject

# (subject, title, transcript). We wrote these short lectures for this project.
LECTURES = [
    ("Biology", "Photosynthesis in plants",
     "Good morning class. Today we will learn how green plants make their own food. "
     "This process is called photosynthesis. Plants need sunlight, water and carbon dioxide for photosynthesis. "
     "The roots take water from the soil, and the leaves take carbon dioxide from the air. "
     "Leaves look green because they contain chlorophyll. Chlorophyll is a pigment that absorbs energy from sunlight. "
     "Inside the leaf, small parts called chloroplasts use this energy to change water and carbon dioxide into glucose. "
     "Glucose is a sugar, and the plant uses it as food. Oxygen is also produced and leaves the plant through tiny pores. "
     "These pores are called stomata. Photosynthesis is important for all living things because it gives food and oxygen. "
     "Plants store extra glucose as starch in roots, stems and seeds. "
     "Please remember that photosynthesis needs light, so it does not happen in complete darkness."),
    ("Physics", "Newton's laws of motion",
     "Let us study the three laws of motion given by Isaac Newton. "
     "The first law says that an object stays at rest or keeps moving at the same speed unless a force acts on it. "
     "This property of an object is called inertia. A passenger moves forward when a bus stops suddenly because of inertia. "
     "The second law connects force, mass and acceleration. Force is equal to mass multiplied by acceleration. "
     "If you push an empty cart and a full cart with the same force, the empty cart gets more acceleration because its mass is smaller. "
     "Force is measured in newtons. The third law says that every action has an equal and opposite reaction. "
     "When you swim, your hands push water backward and the water pushes you forward. "
     "A rocket also uses the third law, because gas goes down and the rocket goes up. "
     "Remember that action and reaction act on two different objects, so they do not cancel each other."),
    ("Computer Science", "What an operating system does",
     "An operating system is the main software that manages a computer. "
     "Windows, Linux and Android are examples of an operating system. "
     "When you open an app, the operating system creates a process. A process is a program that is running. "
     "Many processes run at the same time, but a processor core can work on only one process at a moment. "
     "The scheduler decides which process gets the processor next. It changes between processes very fast, so we feel they all run together. "
     "The operating system also manages memory. It gives memory to each process and takes the memory back when the process ends. "
     "Files are managed by the file system, which stores names, folders and permissions. "
     "Device drivers help the operating system talk to hardware such as a printer or a keyboard. "
     "Security is another job, because one process should not read the memory of another process."),
    ("Computer Science", "How the internet sends data",
     "Think about what happens when you open a website. Your message does not travel as one big piece. "
     "The data is divided into small packets. Every packet carries the address of the sender and the address of the receiver. "
     "This address is called an IP address. Routers read the address and send each packet toward its destination. "
     "Packets from the same message can take different paths through the network. "
     "The TCP protocol puts the packets in the correct order and asks again for any lost packet. "
     "A protocol is a set of rules that both computers follow. Names such as example.com are easier for people than numbers. "
     "The DNS service changes a website name into an IP address. "
     "HTTPS protects the data by encryption, so other people on the network cannot read it. "
     "Without a common protocol, computers from different companies could not share data on one network."),
    ("Economics", "Supply and demand",
     "Today we discuss how the price of a product is decided in a market. "
     "Demand means how much of a product people want to buy at a certain price. "
     "Usually demand falls when the price rises. Supply means how much of a product sellers want to sell at a certain price. "
     "Usually supply rises when the price rises, because sellers can earn more. "
     "The point where supply and demand are equal is called equilibrium. The price at this point is the equilibrium price. "
     "Think about mangoes. In summer the supply of mangoes is high, so the price falls. "
     "At the end of the season the supply is low, so the price rises. "
     "If the price is above equilibrium, sellers have extra stock, and this is called a surplus. "
     "If the price is below equilibrium, many buyers do not get the product, and this is called a shortage. "
     "A change in income, taste or season can move demand and supply."),
]


class Command(BaseCommand):
    help = "Add sample subjects and lectures"

    def handle(self, *args, **options):
        for subject_name, title, transcript in LECTURES:
            subject, _ = Subject.objects.get_or_create(name=subject_name)
            Lecture.objects.get_or_create(
                title=title, owner=None, defaults={"subject": subject, "transcript": transcript}
            )
        self.stdout.write(self.style.SUCCESS(
            f"Ready: {Subject.objects.count()} subjects, {Lecture.objects.count()} lectures"
        ))
