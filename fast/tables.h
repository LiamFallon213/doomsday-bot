// Made by tools/build_fast.py from doomsday_bot/engine.py and odds.py. Don't edit it by hand.
#pragma once
// clang-format off
enum { NC = 34, NL = 10, NM = 7, NT = 28, NO = 12, TURNS = 5, MANA = 6, PAID = 41, HORIZON = 3, CAREFUL = 10, NODE_LIMIT = 40000 };
enum Card { C_Brainstorm = 0, C_Breeding_Pool = 1, C_Carpet_of_Flowers = 2, C_Cauldrons_Gift = 3, C_Cavern_of_Souls = 4, C_Chrome_Mox = 5, C_Consider = 6, C_Consign_to_Memory = 7, C_Dark_Ritual = 8, C_Darkslick_Shores = 9, C_Daze = 10, C_Deathrite_Shaman = 11, C_Demonic_Tutor = 12, C_Doomsday = 13, C_Fatal_Push = 14, C_Flooded_Strand = 15, C_Force_of_Will = 16, C_Island = 17, C_Lurrus_of_the_Dream_Den = 18, C_Manamorphose = 19, C_Mystical_Tutor = 20, C_Narcomoeba = 21, C_Polluted_Delta = 22, C_Ponder = 23, C_Scalding_Tarn = 24, C_Swamp = 25, C_Thassas_Oracle = 26, C_Thought_Scour = 27, C_Thoughtseize = 28, C_Treasure_Cruise = 29, C_Undercity_Sewers = 30, C_Unearth = 31, C_Veil_of_Summer = 32, C_Watery_Grave = 33 };
enum Threat { T_Anointed_Peacekeeper = 0, T_Blood_Moon = 1, T_Bounce = 2, T_Chalice_of_the_Void = 3, T_Consign_to_Memory = 4, T_Containment_Priest = 5, T_Dauthi_Voidwalker = 6, T_Daze = 7, T_Discard = 8, T_Disruptor_Flute = 9, T_Endurance = 10, T_Exile = 11, T_Faerie_Macabre = 12, T_Flusterstorm = 13, T_Force_of_Negation = 14, T_Force_of_Will = 15, T_Graveyard_artifact = 16, T_Harbinger_of_the_Seas = 17, T_Kill = 18, T_Orcish_Bowmasters = 19, T_Ragavan = 20, T_Reanimate = 21, T_Spell_Pierce = 22, T_Stern_Scolding = 23, T_Stifle = 24, T_Strip_Mine = 25, T_Surgical_Extraction = 26, T_Thalia_Guardian_of_Thraben = 27 };
enum Their { O_Anointed_Peacekeeper = 0, O_Blood_Moon = 1, O_Chalice_of_the_Void_on_1 = 2, O_Chalice_of_the_Void_on_2 = 3, O_Containment_Priest = 4, O_Dauthi_Voidwalker = 5, O_Deathrite_Shaman = 6, O_Disruptor_Flute = 7, O_Harbinger_of_the_Seas = 8, O_Magus_of_the_Moon = 9, O_Orcish_Bowmasters = 10, O_Thalia_Guardian_of_Thraben = 11 };
enum CardKind { K_land, K_creature, K_instant, K_sorcery, K_artifact, K_enchantment };
enum LandKind { L_basic, L_shock, L_tapped, L_fast, L_cavern, L_fetch };
static constexpr u8 CKIND[] = {2, 0, 5, 3, 0, 4, 2, 2, 2, 0, 2, 1, 3, 3, 2, 0, 2, 0, 1, 2, 2, 1, 0, 3, 0, 0, 1, 2, 3, 3, 0, 3, 2, 0};
static constexpr u8 CMV[] = {1, 0, 1, 5, 0, 0, 1, 1, 1, 0, 2, 1, 2, 3, 1, 0, 5, 0, 3, 2, 1, 2, 0, 1, 0, 0, 2, 1, 1, 8, 0, 1, 1, 0};
static constexpr u8 CBLUE[] = {1, 0, 0, 0, 0, 0, 1, 1, 0, 0, 1, 0, 0, 0, 0, 0, 1, 0, 0, 0, 1, 1, 0, 1, 0, 0, 1, 1, 0, 1, 0, 0, 0, 0};
static constexpr u8 CNOCAST[] = {0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 1, 0, 0, 1, 0, 0, 1, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0};
static constexpr u8 CDEV[] = {0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 2, 0, 0, 0, 0, 0, 0, 0};
static constexpr i8 CLAND[] = {-1, 0, -1, -1, 1, -1, -1, -1, -1, 2, -1, -1, -1, -1, -1, 3, -1, 4, -1, -1, -1, -1, 5, -1, 6, 7, -1, -1, -1, -1, 8, -1, -1, 9};
static constexpr i8 CMOX[] = {6, -1, 4, 1, -1, -1, 6, 6, 1, -1, 6, 2, 1, 1, 1, -1, 6, -1, 3, 5, 6, 6, -1, 6, -1, -1, 6, 6, 1, 6, -1, 1, 4, -1};
static constexpr u8 CPIPS[][8] = {{2, 0, 0, 0, 0, 0, 0, 0}, {0, 0, 0, 0, 0, 0, 0, 0}, {16, 0, 0, 0, 0, 0, 0, 0}, {4, 255, 255, 255, 255, 0, 0, 0}, {0, 0, 0, 0, 0, 0, 0, 0}, {0, 0, 0, 0, 0, 0, 0, 0}, {2, 0, 0, 0, 0, 0, 0, 0}, {2, 0, 0, 0, 0, 0, 0, 0}, {4, 0, 0, 0, 0, 0, 0, 0}, {0, 0, 0, 0, 0, 0, 0, 0}, {2, 255, 0, 0, 0, 0, 0, 0}, {20, 0, 0, 0, 0, 0, 0, 0}, {4, 255, 0, 0, 0, 0, 0, 0}, {4, 4, 4, 0, 0, 0, 0, 0}, {4, 0, 0, 0, 0, 0, 0, 0}, {0, 0, 0, 0, 0, 0, 0, 0}, {2, 2, 255, 255, 255, 0, 0, 0}, {0, 0, 0, 0, 0, 0, 0, 0}, {5, 5, 255, 0, 0, 0, 0, 0}, {24, 255, 0, 0, 0, 0, 0, 0}, {2, 0, 0, 0, 0, 0, 0, 0}, {2, 255, 0, 0, 0, 0, 0, 0}, {0, 0, 0, 0, 0, 0, 0, 0}, {2, 0, 0, 0, 0, 0, 0, 0}, {0, 0, 0, 0, 0, 0, 0, 0}, {0, 0, 0, 0, 0, 0, 0, 0}, {2, 2, 0, 0, 0, 0, 0, 0}, {2, 0, 0, 0, 0, 0, 0, 0}, {4, 0, 0, 0, 0, 0, 0, 0}, {2, 255, 255, 255, 255, 255, 255, 255}, {0, 0, 0, 0, 0, 0, 0, 0}, {4, 0, 0, 0, 0, 0, 0, 0}, {16, 0, 0, 0, 0, 0, 0, 0}, {0, 0, 0, 0, 0, 0, 0, 0}};
static constexpr u8 LCARD[] = {1, 4, 9, 15, 17, 22, 24, 25, 30, 33};
static constexpr u8 LKIND[] = {1, 4, 3, 5, 0, 5, 5, 0, 2, 1};
static constexpr u8 LTYPES[] = {17, 0, 0, 0, 1, 0, 0, 2, 3, 3};
static constexpr u8 LFINDS[] = {0, 0, 0, 5, 0, 3, 9, 0, 0, 0};
static constexpr u8 LCOLORS[][3] = {{16, 2, 0}, {32, 0, 0}, {2, 4, 0}, {0, 0, 0}, {2, 0, 0}, {0, 0, 0}, {0, 0, 0}, {4, 0, 0}, {2, 4, 0}, {2, 4, 0}};
static constexpr u8 MCOLORS[][3] = {{0, 0, 0}, {4, 0, 0}, {4, 16, 0}, {4, 1, 0}, {16, 0, 0}, {16, 8, 0}, {2, 0, 0}};
static constexpr u8 OCOST[] = {9, 9, 9, 9, 9, 2, 1, 9, 3, 3, 2, 2};
static constexpr u32 HELD_MASK = 97320084u, COUNTER_MASK = 29417616u;
static constexpr u8 TPLAYS[] = {0, 1, 255, 255, 255, 4, 5, 255, 255, 7, 255, 255, 255, 255, 255, 255, 255, 8, 255, 255, 255, 255, 255, 255, 255, 255, 255, 11};
