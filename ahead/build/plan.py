"""Visual plan for 'Get Ahead', line by line (index = paragraph in script.txt).
VO lines: BROLL[i] = Mixkit clip ids, one per sentence (cycled; consecutive repeats play on as one shot).
Presenter lines: chest captions; SIDES = rule moments (original framing first, slide aside, then the words)."""

BROLL = {
    3:  [4806, 47416],                                    # looked it up / the numbers (card on top)
    9:  [4915, 46768, 4806, 4806, 4806, 4806, 41174, 41174],   # tell somebody / professor / the study (card) / a text message to a friend
    12: [23524, 4716],                                    # the Fed asks / a $400 emergency, a tire (card)
    20: [42897, 42897, 42897, 50113, 14949, 14949, 14950],  # 30 min a day (card) / ugly beginning / don't hide it / do another one
    26: [4607, 4607, 23524, 23524, 23524, 23524, 23524, 23524, 23524, 42897, 42897, 4533],  # office / the Saturday math (card) / your Saturdays
    27: [45706, 47214, 47016, 23524, 47214, 34278],       # put it where it grows / index fund / up & down / rent / time / shoes
}
CARD_BG = {7: 46768, 15: 23524}   # stock under the cards that sit on presenter lines

CHAPTERS = {0: 'Get ahead', 5: '1 · Know what ahead means', 11: '2 · Buy some room', 17: '3 · Get paid for a skill',
            22: '4 · Own something', 29: '5 · One small promise', 34: 'Tonight'}

# rule moments on the front camera
SIDES = [
    dict(lines=(5, 5), heading='Thing 1', body=['Know what *ahead* means', 'for *you*']),
    dict(lines=(11, 11), heading='Thing 2', body=['Buy yourself', 'some *room*']),
    dict(lines=(17, 17), heading='Thing 3', body=['Get good at something', 'people *pay* for']),
    dict(lines=(22, 22), heading='Thing 4', body=['Own *something*', "Even if it's small"]),
    dict(lines=(29, 29), heading='Thing 5', body=['One small *promise*', "The one I'm fighting with"]),
    dict(lines=(34, 34), heading='The five', body=['Know what *ahead* means', 'Buy yourself some *room*', 'Get good at *one* thing',
                                                   'Own *something*', 'The *promise*']),
]
# key words (yellow), matched without punctuation
KEY = {'ahead', 'harder', 'laziness', 'room', 'friday', 'coffee', 'in', 'customer', 'cousin', 'deadlines', 'promise', 'week',
       'tired', 'call', 'anyway', 'lazy', 'shoes', 'winning', 'car', 'friend', 'debt', 'cushion', 'practice', 'ideas',
       'customers', 'name', 'job', 'today', 'behind', 'thing', 'paper', 'videos', 'mountain', 'lot', 'tried', 'forms'}
IMPACT = {0}
