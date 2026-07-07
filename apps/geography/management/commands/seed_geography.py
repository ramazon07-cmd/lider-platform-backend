from django.core.management.base import BaseCommand
from django.utils.text import slugify

from apps.geography.models import District, Region


GEOGRAPHY = [
    {
        "name": "Qoraqalpog‘iston Respublikasi",
        "code": "QR",
        "districts": [
            "Amudaryo tumani",
            "Beruniy tumani",
            "Bo‘zatov tumani",
            "Chimboy tumani",
            "Ellikqal’a tumani",
            "Kegeyli tumani",
            "Mo‘ynoq tumani",
            "Nukus tumani",
            "Qanliko‘l tumani",
            "Qo‘ng‘irot tumani",
            "Qorao‘zak tumani",
            "Shumanay tumani",
            "Taxtako‘pir tumani",
            "Taxiatosh tumani",
            "To‘rtko‘l tumani",
            "Xo‘jayli tumani",
            "Nukus shahri",
            "Beruniy shahri",
            "Bo‘ston shahri",
            "Chimboy shahri",
            "Xo‘jayli shahri",
            "Mang‘it shahri",
            "Mo‘ynoq shahri",
            "Qo‘ng‘irot shahri",
            "Taxiatosh shahri",
            "To‘rtko‘l shahri",
            "Shumanay shahri",
        ],
    },
    {
        "name": "Xorazm viloyati",
        "code": "XOR",
        "districts": [
            "Bog‘ot tumani",
            "Gurlan tumani",
            "Xonqa tumani",
            "Hazorasp tumani",
            "Xiva tumani",
            "Qo‘shko‘pir tumani",
            "Shovot tumani",
            "Urganch tumani",
            "Yangiariq tumani",
            "Yangibozor tumani",
            "Tuproqqal’a tumani",
            "Urganch shahri",
            "Xiva shahri",
            "Pitnak shahri",
        ],
    },
    {
        "name": "Navoiy viloyati",
        "code": "NAV",
        "districts": [
            "Konimex tumani",
            "Qiziltepa tumani",
            "Xatirchi tumani",
            "Navbahor tumani",
            "Karmana tumani",
            "Nurota tumani",
            "Tomdi tumani",
            "Uchquduq tumani",
            "Navoiy shahri",
            "Zarafshon shahri",
            "G‘ozg‘on shahri",
            "Uchquduq shahri",
            "Qiziltepa shahri",
            "Nurota shahri",
            "Karmana shahri",
        ],
    },
    {
        "name": "Buxoro viloyati",
        "code": "BUX",
        "districts": [
            "Olot tumani",
            "Buxoro tumani",
            "G‘ijduvon tumani",
            "Jondor tumani",
            "Kogon tumani",
            "Qorako‘l tumani",
            "Qorovulbozor tumani",
            "Peshku tumani",
            "Romitan tumani",
            "Shofirkon tumani",
            "Vobkent tumani",
            "Buxoro shahri",
            "Kogon shahri",
            "Gazli shahri",
            "G‘ijduvon shahri",
            "Qorako‘l shahri",
            "Qorovulbozor shahri",
            "Romitan shahri",
            "Shofirkon shahri",
            "Vobkent shahri",
            "Olot shahri",
            "Galaosiyo shahri",
        ],
    },
    {
        "name": "Samarqand viloyati",
        "code": "SAM",
        "districts": [
            "Bulung‘ur tumani",
            "Ishtixon tumani",
            "Jomboy tumani",
            "Kattaqo‘rg‘on tumani",
            "Qo‘shrabot tumani",
            "Narpay tumani",
            "Nurobod tumani",
            "Oqdaryo tumani",
            "Paxtachi tumani",
            "Payariq tumani",
            "Pastdarg‘om tumani",
            "Samarqand tumani",
            "Toyloq tumani",
            "Urgut tumani",
            "Samarqand shahri",
            "Kattaqo‘rg‘on shahri",
            "Bulung‘ur shahri",
            "Jomboy shahri",
            "Juma shahri",
            "Ishtixon shahri",
            "Nurobod shahri",
            "Oqtosh shahri",
            "Payariq shahri",
            "Urgut shahri",
            "Chelak shahri",
        ],
    },
    {
        "name": "Qashqadaryo viloyati",
        "code": "QAS",
        "districts": [
            "Chiroqchi tumani",
            "Dehqonobod tumani",
            "G‘uzor tumani",
            "Qamashi tumani",
            "Qarshi tumani",
            "Koson tumani",
            "Kasbi tumani",
            "Kitob tumani",
            "Mirishkor tumani",
            "Muborak tumani",
            "Nishon tumani",
            "Shahrisabz tumani",
            "Yakkabog‘ tumani",
            "Ko‘kdala tumani",
            "Qarshi shahri",
            "Shahrisabz shahri",
            "G‘uzor shahri",
            "Kitob shahri",
            "Koson shahri",
            "Muborak shahri",
            "Qamashi shahri",
            "Chiroqchi shahri",
            "Yakkabog‘ shahri",
            "Beshkent shahri",
            "Yangi Nishon shahri",
            "Tallimarjon shahri",
        ],
    },
    {
        "name": "Surxondaryo viloyati",
        "code": "SUR",
        "districts": [
            "Angor tumani",
            "Bandixon tumani",
            "Boysun tumani",
            "Denov tumani",
            "Jarqo‘rg‘on tumani",
            "Qiziriq tumani",
            "Qumqo‘rg‘on tumani",
            "Muzrabot tumani",
            "Oltinsoy tumani",
            "Sariosiyo tumani",
            "Sherobod tumani",
            "Sho‘rchi tumani",
            "Termiz tumani",
            "Uzun tumani",
            "Termiz shahri",
            "Denov shahri",
            "Boysun shahri",
            "Jarqo‘rg‘on shahri",
            "Qumqo‘rg‘on shahri",
            "Sherobod shahri",
            "Sho‘rchi shahri",
            "Sariosiyo shahri",
        ],
    },
    {
        "name": "Jizzax viloyati",
        "code": "JIZ",
        "districts": [
            "Arnasoy tumani",
            "Baxmal tumani",
            "Do‘stlik tumani",
            "Forish tumani",
            "G‘allaorol tumani",
            "Sharof Rashidov tumani",
            "Mirzacho‘l tumani",
            "Paxtakor tumani",
            "Yangiobod tumani",
            "Zomin tumani",
            "Zafarobod tumani",
            "Zarbdor tumani",
            "Jizzax shahri",
            "Dashtobod shahri",
            "Do‘stlik shahri",
            "Gagarin shahri",
            "G‘allaorol shahri",
            "Paxtakor shahri",
            "Zomin shahri",
        ],
    },
    {
        "name": "Sirdaryo viloyati",
        "code": "SIR",
        "districts": [
            "Oqoltin tumani",
            "Boyovut tumani",
            "Guliston tumani",
            "Xovos tumani",
            "Mirzaobod tumani",
            "Sardoba tumani",
            "Sayxunobod tumani",
            "Sirdaryo tumani",
            "Guliston shahri",
            "Yangiyer shahri",
            "Shirin shahri",
            "Sirdaryo shahri",
            "Baxt shahri",
        ],
    },
    {
        "name": "Toshkent viloyati",
        "code": "TOS",
        "districts": [
            "Bekobod tumani",
            "Bo‘stonliq tumani",
            "Bo‘ka tumani",
            "Chinoz tumani",
            "Qibray tumani",
            "Ohangaron tumani",
            "Oqqo‘rg‘on tumani",
            "Parkent tumani",
            "Piskent tumani",
            "Quyichirchiq tumani",
            "Zangiota tumani",
            "O‘rtachirchiq tumani",
            "Yangiyo‘l tumani",
            "Yuqorichirchiq tumani",
            "Toshkent tumani",
            "Nurafshon shahri",
            "Angren shahri",
            "Bekobod shahri",
            "Chirchiq shahri",
            "Olmaliq shahri",
            "Ohangaron shahri",
            "Yangiyo‘l shahri",
            "G‘azalkent shahri",
            "Parkent shahri",
            "Piskent shahri",
            "Chinoz shahri",
            "Keles shahri",
            "Oqqo‘rg‘on shahri",
            "Bo‘ka shahri",
            "Do‘stobod shahri",
            "Eshonguzar shahri",
        ],
    },
    {
        "name": "Namangan viloyati",
        "code": "NAM",
        "districts": [
            "Chortoq tumani",
            "Chust tumani",
            "Kosonsoy tumani",
            "Mingbuloq tumani",
            "Namangan tumani",
            "Norin tumani",
            "Pop tumani",
            "To‘raqo‘rg‘on tumani",
            "Uchqo‘rg‘on tumani",
            "Uychi tumani",
            "Yangiqo‘rg‘on tumani",
            "Yangi Namangan tumani",
            "Namangan shahri",
            "Kosonsoy shahri",
            "Haqqulobod shahri",
            "Pop shahri",
            "To‘raqo‘rg‘on shahri",
            "Yangi Namangan shahri",
            "Uchqo‘rg‘on shahri",
            "Chortoq shahri",
            "Chust shahri",
        ],
    },
    {
        "name": "Farg‘ona viloyati",
        "code": "FAR",
        "districts": [
            "Oltiariq tumani",
            "Bag‘dod tumani",
            "Beshariq tumani",
            "Buvayda tumani",
            "Dang‘ara tumani",
            "Farg‘ona tumani",
            "Furqat tumani",
            "Qo‘shtepa tumani",
            "Quva tumani",
            "Rishton tumani",
            "So‘x tumani",
            "Toshloq tumani",
            "Uchko‘prik tumani",
            "O‘zbekiston tumani",
            "Yozyovon tumani",
            "Farg‘ona shahri",
            "Qo‘qon shahri",
            "Marg‘ilon shahri",
            "Quva shahri",
            "Rishton shahri",
            "Beshariq shahri",
            "Oltiariq shahri",
            "Yaypan shahri",
            "Yangi Marg‘ilon shahri",
        ],
    },
    {
        "name": "Andijon viloyati",
        "code": "AND",
        "districts": [
            "Andijon tumani",
            "Asaka tumani",
            "Baliqchi tumani",
            "Bo‘ston tumani",
            "Buloqboshi tumani",
            "Izboskan tumani",
            "Jalaquduq tumani",
            "Xo‘jaobod tumani",
            "Qo‘rg‘ontepa tumani",
            "Marhamat tumani",
            "Oltinko‘l tumani",
            "Paxtaobod tumani",
            "Shahrixon tumani",
            "Ulug‘nor tumani",
            "Andijon shahri",
            "Asaka shahri",
            "Xonobod shahri",
            "Qo‘rg‘ontepa shahri",
            "Shahrixon shahri",
            "Marhamat shahri",
            "Poytug‘ shahri",
            "Paxtaobod shahri",
            "Xo‘jaobod shahri",
            "Jalaquduq shahri",
            "Qorasuv shahri",
        ],
    },
    {
        "name": "Toshkent shahri",
        "code": "TSH",
        "districts": [
            "Bektemir tumani",
            "Chilonzor tumani",
            "Yashnobod tumani",
            "Mirobod tumani",
            "Mirzo Ulug‘bek tumani",
            "Sergeli tumani",
            "Shayxontohur tumani",
            "Olmazor tumani",
            "Uchtepa tumani",
            "Yakkasaroy tumani",
            "Yunusobod tumani",
            "Yangihayot tumani",
            "Toshkent shahri",
        ],
    },
]


def make_district_code(region_code: str, district_name: str) -> str:
    slug = slugify(district_name) or "unit"
    slug_part = slug.upper().replace("-", "_")[:22]
    base_code = f"{region_code}-{slug_part}"[:30]

    if not District.objects.filter(code=base_code).exists():
        return base_code

    counter = 2
    while True:
        suffix = f"-{counter}"
        candidate = f"{base_code[:30 - len(suffix)]}{suffix}"
        if not District.objects.filter(code=candidate).exists():
            return candidate
        counter += 1


class Command(BaseCommand):
    help = "O‘zbekiston viloyatlari, tumanlari va shaharlarini bazaga kiritadi."

    def handle(self, *args, **options):
        created_regions = 0
        existing_regions = 0
        created_districts = 0
        existing_districts = 0

        for region_item in GEOGRAPHY:
            region, region_created = Region.objects.get_or_create(
                name=region_item["name"],
                defaults={"code": region_item["code"]},
            )

            if region_created:
                created_regions += 1
            else:
                existing_regions += 1

            for district_name in region_item["districts"]:
                district = District.objects.filter(
                    region=region,
                    name=district_name,
                ).first()

                if district:
                    existing_districts += 1
                    continue

                District.objects.create(
                    region=region,
                    name=district_name,
                    code=make_district_code(region_item["code"], district_name),
                )
                created_districts += 1

        self.stdout.write(
            self.style.SUCCESS(
                "Geography seed completed: "
                f"{created_regions} region created, "
                f"{existing_regions} region existed, "
                f"{created_districts} district/city created, "
                f"{existing_districts} district/city existed."
            )
        )