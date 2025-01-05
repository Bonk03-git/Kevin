import cv2
import numpy as np
import glob
import os

def boxes_overlap(boxA, boxB):
    """
    boxA, boxB each are ((x1, y1), (x2, y2))
    where (x1, y1) is top-left and (x2, y2) is bottom-right.
    """
    (Ax1, Ay1), (Ax2, Ay2) = boxA
    (Bx1, By1), (Bx2, By2) = boxB

    # Check if one rectangle is to the left of the other
    if Ax2 < Bx1 or Bx2 < Ax1:
        return False

    # Check if one rectangle is above the other
    if Ay2 < By1 or By2 < Ay1:
        return False

    return True

def get_box_orientation(box):
    """
    Returns 'horizontal' if the longest edge of the box is its width,
    otherwise 'vertical'.
    box: ((x1, y1), (x2, y2))
    """
    (x1, y1), (x2, y2) = box
    width = x2 - x1
    height = y2 - y1

    # If width is >= height, the box's longest edge is horizontal.
    if width >= height:
        return "horizontal"
    else:
        return "vertical"


def calculate_ratio(black_box, white_box):
    """
    Returns the ratio (black_longest_edge / white_shortest_edge).
    Returns None if the white box's shortest edge is 0.
    """
    (bx1, by1), (bx2, by2) = black_box
    bw = bx2 - bx1
    bh = by2 - by1
    black_longest_edge = max(bw, bh)
    black_shortest_edge = min(bw, bh)

    (wx1, wy1), (wx2, wy2) = white_box
    ww = wx2 - wx1
    wh = wy2 - wy1
    white_shortest_edge = min(ww, wh)
    white_longest_edge = max(ww, wh)

    return black_longest_edge / white_shortest_edge, black_shortest_edge / white_longest_edge

def czy_odleglosci_miedzy_srodkami_boxow_zachowane(black_box, white_box, black_box_orientation):

    (bx1, by1), (bx2, by2) = black_box
    bw = bx2 - bx1
    bh = by2 - by1
    b_srodek_w = bx1 + bw/2
    b_srodek_h = by1 + bh/2

    (wx1, wy1), (wx2, wy2) = white_box
    ww = wx2 - wx1
    wh = wy2 - wy1

    if (black_box_orientation == "horizontal" and wx1 < b_srodek_w < wx2) or (black_box_orientation == "vertical" and  wy1 < b_srodek_h < wy2):
        return True
    else:
        return False




def get_longest_edge_midpoint(box):
    """
    Returns the midpoint (x_mid, y_mid) of the box’s longest edge.
    If the longest edge is horizontal, we return the midpoint of the top edge.
    If the longest edge is vertical, we return the midpoint of the left edge.
    """
    (x1, y1), (x2, y2) = box
    width = x2 - x1
    height = y2 - y1

    if width >= height:
        # Longest edge is horizontal
        x_mid = (x1 + x2) / 2
        y_mid = y1  # top edge midpoint
    else:
        # Longest edge is vertical
        x_mid = x1  # left edge midpoint
        y_mid = (y1 + y2) / 2
    return x_mid, y_mid


def get_shortest_edge_midpoint(box):
    """
    Returns the midpoint (x_mid, y_mid) of the box’s shortest edge.
    If the shortest edge is horizontal, we return the midpoint of the top edge.
    If the shortest edge is vertical, we return the midpoint of the left edge.
    """
    (x1, y1), (x2, y2) = box
    width = x2 - x1
    height = y2 - y1

    if width <= height:
        # Shortest edge is horizontal
        x_mid = (x1 + x2) / 2
        y_mid = y1
    else:
        # Shortest edge is vertical
        x_mid = x1
        y_mid = (y1 + y2) / 2
    return x_mid, y_mid

def midpoints_on_same_axis(
    black_mid, white_mid, orientation, tolerance=5
):
    """
    Returns True if the black_mid and white_mid are within `tolerance`
    along the relevant axis (y for horizontal, x for vertical).
    """
    if orientation == "horizontal":
        # Check if their y-coordinates are close
        return abs(black_mid[1] - white_mid[1]) <= tolerance
    else:
        # orientation == "vertical"
        # Check if their x-coordinates are close
        return abs(black_mid[0] - white_mid[0]) <= tolerance

def find_overlapping_pairs(black_boxes, white_boxes, ratio1, ratio2):
    overlaps = []
    ratio1_dol = ratio1 * 0.6
    ratio1_gora = ratio1 * 1.6
    ratio2_dol = ratio2 * 0.6
    ratio2_gora = ratio2 * 1.6
    for i, black_box in enumerate(black_boxes):
        for j, white_box in enumerate(white_boxes):
            if boxes_overlap(black_box, white_box):
                black_orientation = get_box_orientation(black_box)
                white_orientation = get_box_orientation(white_box)
                if black_orientation != white_orientation:

                    blacklongest_whiteshortest, blackshortest_whitelongest = calculate_ratio(black_box, white_box)

                    if ratio1_dol <= blacklongest_whiteshortest <= ratio1_gora and ratio2_dol <= blackshortest_whitelongest <= ratio2_gora and czy_odleglosci_miedzy_srodkami_boxow_zachowane(black_box, white_box, black_orientation):

                        #if midpoints_on_same_axis(black_mid, white_mid, black_orientation, tolerance=5):
                        print(f"Overlap found between black[{i}] and white[{j}], blacklongest_whiteshortest = {blacklongest_whiteshortest:.2f}, blackshortest_whitelongest = {blackshortest_whitelongest:.2f}")
                        overlaps.append((i, j))
    return overlaps

def main():
    # Ścieżka do obrazu z kanałem alfa
    template_path = 'sam_kevin.png'

    # Wczytaj szablon z kanałem alfa
    template = cv2.imread(template_path, cv2.IMREAD_UNCHANGED)  # Użyj cv2.IMREAD_UNCHANGED, aby wczytać kanał alfa
    if template is None:
        print("Błąd: Nie udało się wczytać szablonu.")
        exit()

    # Sprawdź, czy obraz ma kanał alfa
    if template.shape[2] != 4:
        print("Szablon nie posiada kanału alfa.")
        return -1

    wys, szer = template.shape[:2]

    stala_rozmycia = 41
    template_blurred = cv2.GaussianBlur(template, (stala_rozmycia, stala_rozmycia), 0)

    stala_odsiewu_pikseli_zbyt_przezroczystych = 150

    warunki_grup = []
    grupy = {}

#szukanie wartości średniej koloru na template
    for i in range(wys):
        for j in range(szer):
            if template_blurred[i, j, 3] < stala_odsiewu_pikseli_zbyt_przezroczystych:
                template_blurred[i, j, 3] = 0
            else:
                if not warunki_grup:
                    warunki_grup.append([int(template_blurred[i, j, 0]), int(template_blurred[i, j, 1]), int(template_blurred[i, j, 2])])
                    grupy[0] = [(i, j)]
                else:
                    matching_group = None
                    tolerance = 25
                    for idx, warunek in enumerate(warunki_grup):
                        if all(abs(int(template_blurred[i, j, k]) - warunek[k]) <= tolerance for k in range(3)):
                            matching_group = idx
                            break
                    if matching_group is not None:
                        grupy[matching_group].append((i, j))
                    else:
                        new_index = len(warunki_grup)
                        warunki_grup.append([int(template_blurred[i, j, 0]), int(template_blurred[i, j, 1]), int(template_blurred[i, j, 2])])
                        grupy[new_index] = [(i, j)]

    # Obliczanie średnich wartości kolorów dla każdej grupy
    srednie_wartosci = {}
    for group, pixels in grupy.items():
        sum_color = np.array([0, 0, 0])
        for (i, j) in pixels:
            sum_color += template_blurred[i, j, :3]
        srednie_wartosci[group] = (sum_color // len(pixels)).astype(int)

    # Ponowna klasyfikacja pikseli na podstawie wartości średnich
    grupy = {i: [] for i in range(len(warunki_grup))}
    for i in range(wys):
        for j in range(szer):
            if template_blurred[i, j, 3] >= stala_odsiewu_pikseli_zbyt_przezroczystych:
                min_dist = float('inf')
                closest_group = None
                for group, avg_color in srednie_wartosci.items():
                    dist = np.linalg.norm(template_blurred[i, j, :3] - avg_color)
                    if dist < min_dist:
                        min_dist = dist
                        closest_group = group
                grupy[closest_group].append((i, j))

    template_grup = template_blurred.copy()

    # Przypisywanie koloru do pikseli w każdej grupie
    for group, pixels in grupy.items():
        new_color = (group * 10, group * 10, group * 10)
        for (i, j) in pixels:
            template_grup[i, j, 0] = new_color[0]
            template_grup[i, j, 1] = new_color[1]
            template_grup[i, j, 2] = new_color[2]

    # Znajdowanie największej i drugiej największej grupy
    grupy_sorted = sorted(grupy.items(), key=lambda item: len(item[1]), reverse=True)
    largest_group = grupy_sorted[0][0]
    second_largest_group = grupy_sorted[1][0]

    wartosc_srednia_largest_group = srednie_wartosci[largest_group]
    wartosc_srednia_second_largest_group = srednie_wartosci[second_largest_group]

    jpg_obrazy = glob.glob(os.path.join('.', '*.jpg'))

    numer = 1
    ratio1, ratio2 = 0,0

    for obraz in jpg_obrazy:

        obraz_1 = cv2.imread(obraz, cv2.IMREAD_UNCHANGED)
        wys, szer = obraz_1.shape[:2]

        stala_rozmycia = 11
        obraz_1_rozmyty = cv2.GaussianBlur(obraz_1, (stala_rozmycia, stala_rozmycia), 0)
        maska_1 = obraz_1_rozmyty.copy()

        zakres = 27

        indeksy_pikseli_bialych = []
        indeksy_pikseli_czarnych = []

        for i in range(wys):
            for j in range(szer):
                pixel = obraz_1_rozmyty[i, j, :3]
                if( wartosc_srednia_largest_group[0] - zakres <= pixel[0] <= wartosc_srednia_largest_group[0] + zakres and
                wartosc_srednia_largest_group[1] - zakres <= pixel[1] <= wartosc_srednia_largest_group[1] + zakres and
                wartosc_srednia_largest_group[2] - zakres <= pixel[2] <= wartosc_srednia_largest_group[2] + zakres):
                    maska_1[i, j, 0] = 0
                    maska_1[i, j, 1] = 0
                    maska_1[i, j, 2] = 0
                    indeksy_pikseli_czarnych.append([i,j])
                elif( wartosc_srednia_second_largest_group[0] - zakres <= pixel[0] <= wartosc_srednia_second_largest_group[0] + zakres and
                wartosc_srednia_second_largest_group[1] - zakres <= pixel[1] <= wartosc_srednia_second_largest_group[1] + zakres and
                wartosc_srednia_second_largest_group[2] - zakres <= pixel[2] <= wartosc_srednia_second_largest_group[2] + zakres):
                    maska_1[i, j, 0] = 255
                    maska_1[i, j, 1] = 255
                    maska_1[i, j, 2] = 255
                    indeksy_pikseli_bialych.append([i,j])
                else:
                    maska_1[i, j, 0] = 100
                    maska_1[i, j, 1] = 100
                    maska_1[i, j, 2] = 100


        mask_biala = np.zeros((wys, szer), dtype=np.uint8)
        mask_czarna = np.zeros((wys, szer), dtype=np.uint8)

        for (i, j) in indeksy_pikseli_bialych:
            mask_biala[i, j] = 255

        for (i, j) in indeksy_pikseli_czarnych:
            mask_czarna[i, j] = 255

        # Znajdowanie konturów dla białych pikseli
        contours_biala, _ = cv2.findContours(mask_biala, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

        # Znajdowanie konturów dla czarnych pikseli
        contours_czarna, _ = cv2.findContours(mask_czarna, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

        # Rysowanie bounding boxów na obrazie
        output_image = obraz_1.copy()

        boxy_biale =[]
        boxy_czarne =[]

        # Bounding boxy dla białych pikseli
        for contour in contours_biala:
            x, y, w, h = cv2.boundingRect(contour)
            boxy_biale.append(((x,y),(x + w, y + h)))

        # Bounding boxy dla czarnych pikseli
        for contour in contours_czarna:
            x, y, w, h = cv2.boundingRect(contour)
            boxy_czarne.append(((x, y), (x + w, y + h)))
        if numer == 1:
            template_rozmyty = cv2.GaussianBlur(template_blurred, (stala_rozmycia, stala_rozmycia), 0)
            maska_template = template_rozmyty.copy()
            wys, szer = template.shape[:2]

            indeksy_pikseli_bialych_template = []
            indeksy_pikseli_czarnych_template = []

            for i in range(wys):
                for j in range(szer):
                    pixel = template_rozmyty[i, j, :3]
                    if (wartosc_srednia_largest_group[0] - zakres <= pixel[0] <= wartosc_srednia_largest_group[0] + zakres and
                            wartosc_srednia_largest_group[1] - zakres <= pixel[1] <= wartosc_srednia_largest_group[
                                1] + zakres and
                            wartosc_srednia_largest_group[2] - zakres <= pixel[2] <= wartosc_srednia_largest_group[2] + zakres):
                        maska_template[i, j, 0] = 0
                        maska_template[i, j, 1] = 0
                        maska_template[i, j, 2] = 0
                        indeksy_pikseli_czarnych_template.append([i, j])
                    elif (wartosc_srednia_second_largest_group[0] - zakres <= pixel[0] <= wartosc_srednia_second_largest_group[
                        0] + zakres and
                          wartosc_srednia_second_largest_group[1] - zakres <= pixel[1] <= wartosc_srednia_second_largest_group[
                              1] + zakres and
                          wartosc_srednia_second_largest_group[2] - zakres <= pixel[2] <= wartosc_srednia_second_largest_group[
                              2] + zakres):
                        maska_template[i, j, 0] = 255
                        maska_template[i, j, 1] = 255
                        maska_template[i, j, 2] = 255
                        indeksy_pikseli_bialych_template.append([i, j])
                    else:
                        maska_template[i, j, 0] = 100
                        maska_template[i, j, 1] = 100
                        maska_template[i, j, 2] = 100

            mask_biala_template = np.zeros((wys, szer), dtype=np.uint8)
            mask_czarna_template = np.zeros((wys, szer), dtype=np.uint8)

            for (i, j) in indeksy_pikseli_bialych_template:
                mask_biala_template[i, j] = 255

            for (i, j) in indeksy_pikseli_czarnych_template:
                mask_czarna_template[i, j] = 255

            # Znajdowanie konturów dla białych pikseli
            contours_biala_template, _ = cv2.findContours(mask_biala_template, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            # Znajdowanie konturów dla czarnych pikseli
            contours_czarna_template, _ = cv2.findContours(mask_czarna_template, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)


            bialy_box_kevin = ()
            czarny_box_kevin = ()

            # Bounding boxy dla białych pikseli
            for contour in contours_biala_template:
                x, y, w, h = cv2.boundingRect(contour)
                bialy_box_kevin = ((x, y), (x + w, y + h))

            # Bounding boxy dla czarnych pikseli

            for contour in contours_czarna_template:
                x, y, w, h = cv2.boundingRect(contour)
                czarny_box_kevin = ((x, y), (x + w, y + h))

            ratio1, ratio2 = calculate_ratio(czarny_box_kevin, bialy_box_kevin)

        all_overlaps = find_overlapping_pairs(boxy_czarne, boxy_biale, ratio1, ratio2)

        for b, w in all_overlaps:
            b1, b2 = boxy_czarne[b]
            w1, w2 = boxy_biale[w]
            rog_obramowania_1_x, rog_obramowania_1_y, rog_obramowania_2_x, rog_obramowania_2_y, stala_obwodu = 0,0,0,0,5
            if b1[0] < w1[0]:
                rog_obramowania_1_x = b1[0] - stala_obwodu
            else:
                rog_obramowania_1_x = w1[0] - stala_obwodu
            if b1[1] < w1[1]:
                rog_obramowania_1_y = b1[1] - stala_obwodu
            else:
                rog_obramowania_1_y = w1[1] - stala_obwodu
            if b2[0] < w2[0]:
                rog_obramowania_2_x = w2[0] + stala_obwodu
            else:
                rog_obramowania_2_x = b2[0] + stala_obwodu
            if b2[1] < w2[1]:
                rog_obramowania_2_y = w2[1] + stala_obwodu
            else:
                rog_obramowania_2_y = b2[1] + stala_obwodu

            cv2.rectangle(output_image, b1, b2, (0, 255, 0), 1)  # Bounding box w kolorze zielonym (B, G, R)
            cv2.rectangle(output_image, w1, w2, (255, 0, 0), 1)  # Bounding box w kolorze niebieskim (B, G, R)
            cv2.rectangle(output_image, (rog_obramowania_1_x, rog_obramowania_1_y),(rog_obramowania_2_x, rog_obramowania_2_y), (0, 0, 255), 5)

        # Zapisanie obrazu z bounding boxami
        cv2.imwrite('obraz_' + str(numer) + '.png', output_image)
        numer += 1

if __name__ == "__main__":
    main()
