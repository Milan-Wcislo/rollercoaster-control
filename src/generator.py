"""Jakub 3.0: Generator pliku test_run.csv"""
"""Wersja wstępna, kod do skrócenia"""

import csv
import random

def generator(rows, seed, err_percentage):
    random.seed(seed)
    weight1 = random.randint(550, 1200)
    weight2 = random.randint(550, 1200)
    interval = random.randint(15000, 25000)
    index = 0
    data1 = []
    t = 0
    t_2 = interval
    t_s = None
    t_s2 = None
    t_w = 0
    t_w2 = 0
    lap = 0
    stop = 0
    lap2 = 0
    stop2 = 0

    while index <= rows:
        row = []
        row.append(random.randint(t+500, t+1500))
        t = row[0]
        if lap == stop:
            t_s = t - (lap*40500+stop*25000)
            t_w = 0
            if t_s >= 40500:
                t_s = 0
                lap += 1
        else:
            t_w = t - (lap*40500+stop*25000)
            t_s = 0
            if t_w >= 25000:
                t_w = 0
                stop += 1
        if t_s > 0 and t_s < 10000:
            row.append("Lift Hill")
        if t_s >= 10000 and t_s < 40000:
            row.append("Main Track")
        if t_s >= 40000 and t_s < 40500:
            row.append("Station Brakes")
        if t_s == 0:
            row.append("Station")
        row.append("1")
        row.append("READING")
        row.append(weight1)
        row.append("OK")
        data1.append(row)
        row2 = []
        row2.append(random.randint(t_2+500, t_2+1500))
        t_2 = row2[0]
        if lap2 == stop2:
            t_s2 = t_2 - (interval+lap2*40500+stop2*25000)
            t_w2 = 0
            if t_s2 >= 40500:
                t_s2 = 0
                lap2 += 1
        else:
            t_w2 = t_2 - (interval+lap2*40500+stop2*25000)
            t_s2 = 0
            if t_w2 >= 25000:
                t_w2 = 0
                stop2 += 1
        if t_s2 > 0 and t_s2 < 10000:
            row2.append("Lift Hill")
        if t_s2 >= 10000 and t_s2 < 40000:
            row2.append("Main Track")
        if t_s2 >= 40000 and t_s2 < 40500:
            row2.append("Station Brakes")
        if t_s2 == 0:
            row2.append("Station")
        row2.append("2")
        row2.append("READING")
        row2.append(weight2)
        row2.append("OK")
        data1.append(row2)
        index += 2

    i = 0
    j = 0
    while i <= lap and j <= stop:
        data1.append([i*40500+j*25000, "Station", "1", "DEPARTURE_REQUEST", weight1, "OK"])
        data1.append([i*40500+j*25000, "Station", "1", "EXIT", weight1, "OK"])
        data1.append([i*40500+j*25000, "Lift Hill", "1", "ENTER", weight1, "OK"])
        data1.append([10000+i*40500+j*25000, "Lift Hill", "1", "EXIT", weight1, "OK"])
        data1.append([10000+i*40500+j*25000, "Main Track", "1", "ENTER", weight1, "OK"])
        data1.append([40000+i*40500+j*25000, "Main Track", "1", "EXIT", weight1, "OK"])
        data1.append([40000+i*40500+j*25000, "Station Brakes", "1", "ENTER", weight1, "OK"])
        data1.append([40500+i*40500+j*25000, "Station Brakes", "1", "EXIT", weight1, "OK"])
        data1.append([40500+i*40500+j*25000, "Station", "1", "ENTER", weight1, "OK"])
        i += 1
        j += 1

    
    
    i2 = 0
    j2 = 0
    while i2 <= lap2 and j2 <= stop2:
        data1.append([interval+i2*40500+j2*25000, "Station", "2", "DEPARTURE_REQUEST", weight2, "OK"])
        data1.append([interval+i2*40500+j2*25000, "Station", "2", "EXIT", weight2, "OK"])
        data1.append([interval+i2*40500+j2*25000, "Lift Hill", "2", "ENTER", weight2, "OK"])
        data1.append([interval+10000+i2*40500+j2*25000, "Lift Hill", "2", "EXIT", weight2, "OK"])
        data1.append([interval+10000+i2*40500+j2*25000, "Main Track", "2", "ENTER", weight2, "OK"])
        data1.append([interval+40000+i2*40500+j2*25000, "Main Track", "2", "EXIT", weight2, "OK"])
        data1.append([interval+40000+i2*40500+j2*25000, "Station Brakes", "2", "ENTER", weight2, "OK"])
        data1.append([interval+40500+i2*40500+j2*25000, "Station Brakes", "2", "EXIT", weight2, "OK"])
        data1.append([interval+40500+i2*40500+j2*25000, "Station", "2", "ENTER", weight2, "OK"])
        i2 += 1
        j2 += 1

    data1.sort(key=lambda x: x[0])
    data1 = data1[:rows]

    x = int(rows * err_percentage)
    i_list = [i for i in range(rows)]
    r_list = random.sample(i_list, x)
    # for i in r_list:
    #     r = random.randint(0, 5)
    #     if r == 0:
    #         data1[i][0] = random.choice(["abc", "", "ERROR", "-50"])
    #     elif r == 1:
    #         data1[i][1] = random.choice(["Unknown_Zone", ""])
    #     elif r == 2:
    #         data1[i][2] = random.choice(["3", "-1", "abc", ""])
    #     elif r == 3:
    #         data1[i][3] = random.choice(["UNKNOWN", ""])
    #     elif r == 4:
    #         data1[i][4] = random.choice([0, -50, "NA", "", None])
    #     elif r == 5:
    #         data1[i][5] = random.choice(["ERROR", "OFFLINE", ""])

    with open("tests/test_run.csv", mode="w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f, delimiter=";")
        writer.writerow(["time_ms", "zone", "train_id", "event", "weight_kg", "sensor_status"])
        for i in data1:
            writer.writerow(i)
    return None

generator()
