"""Visual plan for 'Rich vs Freedom', line by line (index = paragraph in script.txt).
VO lines: BROLL[i] = Mixkit clip ids, one per sentence (cycled). Presenter lines: captions; SIDES = rule moments."""

BROLL = {
    1:  [4029, 3090, 42716, 42732, 8603, 4607, 23584, 23584, 23590, 23590],   # the house, patio, friends, changing jobs, "time off?"
    4:  [15923, 4520, 4344, 339, 833, 35369, 35875, 34278, 35811],             # out of high school, free time, the club, the shoes
    7:  [44530, 48394],                                                         # Tuesday afternoon / living like that next door
    15: [47214, 47016, 45706, 15064, 36058],                                    # index fund, retirement, rental property
    20: [26667, 46768, 4533, 48394],                                            # Freedom: lived below his means, kept buying assets
    27: [42716, 47028],                                                         # enjoy the beautiful house
}
DIMBG = {9: 23476, 12: 33464, 24: 46768}

CHAPTERS = {0: 'Rich & Freedom', 3: 'My story', 6: 'Real wealth', 11: 'Assets vs liabilities', 15: 'What pays you',
            17: 'The numbers', 20: 'Freedom', 24: 'Tonight'}

# rule moments on the front camera: original framing first, slide him aside, then the words (DNA)
SIDES = [
    dict(lines=(6, 6), heading='Real wealth', body=['Own things that *pay you*', 'Enough to live,', 'work or not']),
    dict(lines=(11, 11), heading='Two words', body=['Liability: money *out*', 'Asset: money *in*']),
    dict(lines=(16, 16), heading='My favorite: a business', body=['Cut what eats your money', 'Start on the side, keep your job', 'One customer. Better. *More.*']),
]
KEY = {'rich.': 'y', 'freedom.': 'y', 'weeks.': 'y', 'club.': 'y', 'shoes.': 'y', 'free.': 'y', 'lessons.': 'y', 'wealth': 'y',
       'money.': 'y', 'first.': 'y', 'liabilities,': 'y', 'asset': 'y', 'house?': 'y', 'investment.': 'y', 'business.': 'y',
       'customer.': 'y', 'no.': 'y', 'happening.': 'y', 'fund."': 'y', 'lesson.': 'y', 'useful.': 'y', 'first,': 'y',
       'small.': 'y', 'anyway,': 'y', 'okay?"': 'y', 'friend?': 'y', 'empty,': 'y', 'joke.': 'y'}
IMPACT = {2}
