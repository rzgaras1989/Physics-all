"""grade 11, section 4: the answers of the book are written under the questions; the Word file lost part of the boxes
(floating pictures, page breaks).  Hand-reviewed list of the repairs, applied by solwrap (see its doc string)."""
ANS = dict(kind='ans', label='وەڵام')
OPS = [
    # بەندی ٤-١  (exercise / review answers that spilled out of their box)
    {'op': 'merge', 'sol': 'k4-0063', 'a': 'k4-0064', 'b': 'k4-0067'},
    {'op': 'before', 'id': 'k4-0073', 'ref': 'k4-0072'},
    dict(op='wrap', a='k4-0069', b='k4-0073', **ANS),
    # بەندی ٤-٢
    {'op': 'before', 'id': 'k4-0148', 'ref': 'k4-0147'},                  # the sled picture belongs to the question
    {'op': 'merge', 'sol': 'k4-0147', 'a': 'k4-0149', 'b': 'k4-0151'},
    {'op': 'before', 'id': 'k4-0177', 'ref': 'k4-0179'},                  # the photo opens the part «ماتەوزە»
    {'op': 'unwrap', 'id': 'k4-0208'},
    {'op': 'before', 'id': 'k4-0209', 'ref': 'k4-0206'},                  # the bungee picture belongs to the question
    dict(op='wrap', a='k4-0206', b='k4-0214', **ANS),
    {'op': 'merge', 'sol': 'k4-0225', 'a': 'k4-0226', 'b': 'k4-0230'},
    dict(op='wrap', a='k4-0237', b='k4-0242', **ANS),
    # بەندی ٤-٣
    {'op': 'merge', 'sol': 'k4-0275', 'a': 'k4-0276', 'b': 'k4-0280'},
    dict(op='wrap', a='k4-0318', b='k4-0322', **ANS),
    # بەندی ٤-٤
    {'op': 'before', 'id': 'k4-0355', 'ref': 'k4-0354'},                  # the box «فیزیا و ژیان» comes after the bullet
    dict(op='wrap', a='k4-0356', b='k4-0358', **ANS),
    dict(op='wrap', a='k4-0367', b='k4-0372', **ANS),
    {'op': 'merge', 'sol': 'k4-0384', 'a': 'k4-0380', 'b': 'k4-0380'},
    {'op': 'unwrap', 'id': 'k4-0396'},
    {'op': 'merge', 'sol': 'k4-0391', 'a': 'k4-0392', 'b': 'k4-0395'},
]
