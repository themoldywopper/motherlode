import pickle
from common import *
from patterns import patterns
from gen_wordnet import members, entries
A = 'first last len words rare tok'
SETS = [
 # id, wording, category, q cap, spec, patterns
 ('animal', 'an animal', 'nature', 5, 'chordate.1 invertebrate.1', A),
 ('mammal', 'a mammal', 'nature', 5, 'mammal.1', 'first words tok'),
 ('bird', 'a bird', 'nature', 5, 'bird.1', 'first last words tok'),
 ('fish', 'a fish', 'nature', 4, 'fish.1', 'first last words tok'),
 ('insect', 'an insect', 'nature', 4, 'insect.1', 'first words tok'),
 ('reptile', 'a reptile or amphibian', 'nature', 4, 'reptile.1 amphibian.3', 'first words tok'),
 ('plant', 'a plant', 'nature', 5, 'vascular_plant.1 bryophyte.1', A),
 ('tree', 'a tree', 'nature', 5, 'tree.1', 'first words tok'),
 ('flower', 'a flower', 'nature', 5, 'flower.1 wildflower.1', 'first words tok'),
 ('shrub', 'a shrub', 'nature', 3, 'shrub.1', 'first tok'),
 ('food', 'a food', 'food', 5, 'food.2 -beverage.1 -vitamin.1 -nutriment.1 baked_goods.1 meat.1 edible_fruit.1 vegetable.1 dish.2 sweet.3 dairy_product.1 condiment.1 seafood.1', A),
 ('fruitveg', 'a fruit or vegetable', 'food', 5, 'edible_fruit.1 vegetable.1', 'first last words rare'),
 ('drink', 'a drink', 'food', 5, 'beverage.1', 'first last words rare tok'),
 ('dish', 'a cooked dish', 'food', 5, 'dish.2 soup.1 stew.2', 'first words tok'),
 ('clothing', 'an item of clothing', 'everyday', 5, 'clothing.1 -armor_plate.1 footwear.2 headdress.1', A),
 ('tool', 'a tool or utensil', 'everyday', 5, 'tool.1 utensil.1 implement.1 -writing_implement.1', A),
 ('machine', 'a machine or device', 'everyday', 5, 'device.1 machine.1 -web_site.1', A),
 ('container', 'a container', 'everyday', 5, 'container.1 -vehicle.1 -wheeled_vehicle.1', 'first last words rare tok'),
 ('vehicle', 'a vehicle', 'everyday', 5, 'vehicle.1 -rocket.1', 'first last words rare tok'),
 ('building', 'a building or structure', 'places', 5, 'structure.1 building.1', A),
 ('room', 'a room or part of a building', 'places', 5, 'room.1 ~building.1 structural_member.1 area.5 -yard.2', 'first tok'),
 ('job', 'a job', 'people', 5, 'worker.1 health_professional.1 scientist.1 entertainer.1 educator.1 lawman.1 artist.1 professional.1 leader.1 -slave.1', A),
 ('music', 'a musical instrument', 'music', 5, 'musical_instrument.1', 'first last words rare'),
 ('sport', 'a sport or game', 'sport', 5, 'sport.1 game.1 athletic_game.1 water_sport.1 child\'s_game.1 card_game.1', 'first last words rare tok'),
 ('body', 'a part of the body', 'body', 5, 'body_part.1', A),
 ('disease', 'a disease or medical condition', 'body', 5, 'ill_health.1 illness.1 disease.1 symptom.1 injury.1 disorder.1', A),
 ('medicine', 'a medicine', 'body', 4, 'medicine.2', 'first last tok'),
 ('fabric', 'a fabric', 'everyday', 4, 'fabric.1', 'first last words rare'),
 ('furniture', 'a piece of furniture', 'everyday', 5, 'furniture.1 furnishing.2', 'first words tok'),
 ('weapon', 'a weapon', 'history', 4, 'weapon.1 weaponry.1', 'first words'),
 ('trait', 'a personality trait', 'everyday', 5, 'trait.1', 'first last rare'),
 ('emotion', 'an emotion or feeling', 'everyday', 5, 'feeling.1 emotion.1', 'first last rare'),
 ('subject', 'a subject you can study', 'science', 5, 'discipline.1', 'first last words tok'),
 ('substance', 'a substance or material', 'science', 4, 'material.1 substance.1 -food.1 -beverage.1', A),
 ('chemical', 'a chemical substance', 'science', 3, 'chemical.1 compound.2 chemical_element.1', 'first last words tok'),
 ('mineral', 'a rock, gemstone or mineral', 'nature', 4, 'mineral.1 rock.2 gem.2 transparent_gem.1', 'first last'),
 ('sound', 'a sound', 'everyday', 5, 'sound.4 noise.1 sound.1', 'first last'),
 ('crime', 'a crime or wrongdoing', 'everyday', 4, 'crime.1 wrongdoing.2', 'first last'),
 ('event', 'a social event or ceremony', 'everyday', 4, 'social_event.1 ceremony.3 gathering.1 religious_ceremony.1 contest.1 show.3', 'first last rare'),
 ('landform', 'a natural feature of the landscape', 'nature', 5, 'geological_formation.1 body_of_water.1 land.4 tract.1', 'first last'),
 ('weather', 'a type of weather or natural phenomenon', 'nature', 4, 'natural_phenomenon.1', 'first last'),
 ('decor', 'a decoration, jewel or ornament', 'everyday', 4, 'decoration.1 adornment.1 gem.2', 'first'),
 ('shop', 'a shop, office or workplace', 'places', 4, 'place_of_business.1 workplace.1 establishment.4 institution.2', 'first last tok'),
 ('relative', 'a word for a person', 'people', 5, 'relative.1 adult.1 juvenile.1 friend.1 associate.1 traveler.1', 'first last'),
 ('unit', 'a unit of measurement', 'science', 4, 'unit_of_measurement.1 -monetary_unit.1', 'first last'),
 ('money', 'a currency or unit of money', 'places', 3, 'monetary_unit.1 currency.1', 'first last'),
 ('document', 'a document or piece of writing', 'everyday', 4, 'document.1 writing.2 publication.1', 'first last words tok'),
 ('hobby', 'an activity people do for fun', 'everyday', 5, 'diversion.1 exercise.1', 'first last rare'),
 ('shape', 'a shape', 'science', 4, 'shape.2 figure.6 solid_figure.1 -amorphous_shape.1 -sculpture.1', 'first last'),
 ('household', 'something found in a home', 'everyday', 5, 'furnishing.2 home_appliance.1 kitchen_utensil.1 tableware.1 linen.3 toiletry.1 container.1 furniture.1 lamp.1 plaything.1 floor_cover.1 -vehicle.1 -wheeled_vehicle.1 -coffin.1', 'first last words rare'),
 ('equipment', 'a piece of equipment', 'everyday', 4, 'equipment.1 -weaponry.1', 'first words tok'),
 ('action', 'an action or activity', 'everyday', 4, 'activity.1 action.1 -sexual_activity.1', A),
 ('quality', 'a quality or characteristic', 'everyday', 3, 'quality.1 property.2', 'first last'),
 ('state', 'a state or condition', 'everyday', 3, 'condition.1 state.2 -pathological_state.1', 'first last'),
 ('idea', 'an idea, belief or theory', 'culture', 3, 'idea.1 belief.1 theory.1 doctrine.1', 'first last'),
 ('group', 'a group of people', 'people', 4, 'social_group.1 gathering.1 -political_unit.1', 'first last words tok'),
 ('place', 'a kind of place', 'places', 4, 'region.3 geographical_area.1 tract.1 land.4 facility.1', 'first last tok'),
 ('covering', 'something that covers or protects', 'everyday', 3, 'covering.2 protective_covering.1 -clothing.1 shelter.1', 'first last tok'),
 ('artwork', 'a work or form of art, music or writing', 'culture', 4, 'art.1 creation.2 musical_composition.1 literary_composition.1 music.1', 'first last tok'),
 ('message', 'something people say or write', 'words', 3, 'message.2 statement.1 speech_act.1', 'first last'),
]
if __name__ == '__main__':
    W1 = Writer('wn-patterns')
    big = {}
    for sid, np, c, q, spec, do in SETS:
        e = entries(members(spec))
        big[sid] = (np, c, q, e, do)
        k = patterns(W1, sid, np, c, q, e, do)
        print(sid, len(e), k, end=' · ')
    W1.close()
    pickle.dump(big, open(WORK + '/bigsets.pickle', 'wb'))
