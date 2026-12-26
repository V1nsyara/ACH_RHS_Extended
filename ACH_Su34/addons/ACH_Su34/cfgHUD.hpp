// ACH_Su34: ИЛС и экраны, собран su34/src/tools/stage3_hud.js. Руками не править.

class MFD
{
	class AirplaneHUD
	{
		topleft = "hud lh";
		topright = "hud ph";
		bottomleft = "hud ld";
		enableparallax = 1;
		borderleft = 0;
		borderright = 0;
		bordertop = 0;
		borderbottom = 0;
		color[] = {0, 1, 0, 0.1};
		font = "rhs_digital_font_rus";
		turret[] = {-1};
		class material
		{
			ambient[] = {10, 10, 10, 1};
			diffuse[] = {10, 10, 10, 1};
			emissive[] = {400, 200, 200, 1};
		};
		class Bones
		{
			class PlaneOrientation
			{
				type = "fixed";
				refreshrate = 0.1;
				pos[] = {0.5, 0.52999997};
			};
			class ClimbFixed
			{
				type = "fixed";
				pos[] = {0.898, 0.69999999};
			};
			class ClimbRotate
			{
				type = "rotational";
				source = "vspeed";
				sourcescale = 1;
				center[] = {0.88, 0.69999999};
				min = -30;
				max = 30;
				minangle = -90;
				maxangle = 90;
				aspectratio = 1.01724;
			};
			class WeaponAim
			{
				type = "vector";
				source = "weapon";
				pos0[] = {0.5, 0.52999997};
				pos10[] = {1.08, 1.12};
			};
			class Velocity
			{
				type = "vector";
				source = "velocity";
				pos0[] = {0.5, 0.52999997};
				pos10[] = {1.08, 1.12};
			};
			class HorizonBankSource
			{
				type = "rotational";
				source = "HorizonBank";
				center[] = {0.5, 0.52999997};
				min = -6.2831001;
				max = 6.2831001;
				minangle = -360;
				maxangle = 360;
			};
			class HorizonBankInverted
			{
				type = "rotational";
				source = "HorizonBank";
				center[] = {0.5, 0.52999997};
				min = -6.2831001;
				max = 6.2831001;
				minangle = 360;
				maxangle = -360;
				refreshrate = 0.1;
			};
			class HorizonBankRotFull
			{
				type = "rotational";
				source = "horizonBank";
				center[] = {0, 0};
				min = -3.1415999;
				max = 3.1415999;
				minangle = -180;
				maxangle = 180;
				aspectratio = 1;
			};
			class Level0
			{
				source = "horizonDive";
				type = "linear";
				angle = 0;
				min = -3.4000001;
				max = 3.4000001;
				minpos[] = {0.5, 4.7800002};
				maxpos[] = {0.5, -3.72};
				refreshrate = 0.1;
			};
			class TerrainBone
			{
				type = "linear";
				source = "altitudeAGL";
				sourcescale = 1;
				min = 0;
				max = 200;
				minpos[] = {0, 0.66600001};
				maxpos[] = {0, 0.40000001};
			};
			class ImpactPoint
			{
				type = "vector";
				source = "ImpactPoint";
				pos0[] = {0.5, 0.52999997};
				pos10[] = {1.08, 1.12};
			};
			class ImpactPointRelative
			{
				type = "vector";
				source = "impactpointweaponRelative";
				pos0[] = {0.5, 0.52999997};
				pos10[] = {1.08, 1.12};
			};
			class Limit0109
			{
				type = "limit";
				limits[] = {0.1, 0.1, 0.89999998, 0.89999998};
			};
			class Target
			{
				source = "target";
				type = "vector";
				pos0[] = {0.5, 0.52999997};
				pos10[] = {1.08, 1.12};
			};
			class TargetingPodTarget
			{
				source = "pilotcamera";
				type = "vector";
				pos0[] = {0.5, 0.52999997};
				pos10[] = {1.08, 1.12};
			};
			class WPPoint
			{
				type = "vector";
				source = "WPPoint";
				pos0[] = {0.5, 0.52999997};
				pos10[] = {1.08, 1.12};
			};
			class MissileFlightTimeRot1
			{
				type = "rotational";
				source = "MissileFlightTime";
				sourcescale = 1;
				center[] = {0, 0};
				min = 0;
				max = 0.5;
				minangle = 0;
				maxangle = 18;
				aspectratio = 1.01724;
			};
			class MissileFlightTimeRot2: MissileFlightTimeRot1
			{
				maxangle = 37;
				max = 2;
			};
			class MissileFlightTimeRot3: MissileFlightTimeRot1
			{
				maxangle = 55.5;
				max = 3;
			};
			class MissileFlightTimeRot4: MissileFlightTimeRot1
			{
				maxangle = 74;
				max = 4;
			};
			class MissileFlightTimeRot5: MissileFlightTimeRot1
			{
				maxangle = 92.5;
				max = 5;
			};
			class MissileFlightTimeRot6: MissileFlightTimeRot1
			{
				maxangle = 111;
				max = 6;
			};
			class MissileFlightTimeRot7: MissileFlightTimeRot1
			{
				maxangle = 129.5;
				max = 7;
			};
			class MissileFlightTimeRot8: MissileFlightTimeRot1
			{
				maxangle = 148;
				max = 8;
			};
			class MissileFlightTimeRot9: MissileFlightTimeRot1
			{
				maxangle = 166.5;
				max = 9;
			};
			class MissileFlightTimeRot10: MissileFlightTimeRot1
			{
				maxangle = 185;
				max = 10;
			};
			class MissileFlightTimeRot11: MissileFlightTimeRot1
			{
				maxangle = 203.5;
				max = 11;
			};
			class MissileFlightTimeRot12: MissileFlightTimeRot1
			{
				maxangle = 222;
				max = 12;
			};
			class MissileFlightTimeRot13: MissileFlightTimeRot1
			{
				maxangle = 240.5;
				max = 13;
			};
			class MissileFlightTimeRot14: MissileFlightTimeRot1
			{
				maxangle = 259;
				max = 14;
			};
			class MissileFlightTimeRot15: MissileFlightTimeRot1
			{
				maxangle = 277.5;
				max = 15;
			};
			class MissileFlightTimeRot16: MissileFlightTimeRot1
			{
				maxangle = 296;
				max = 16;
			};
			class MissileFlightTimeRot17: MissileFlightTimeRot1
			{
				maxangle = 314.5;
				max = 17;
			};
			class MissileFlightTimeRot18: MissileFlightTimeRot1
			{
				maxangle = 333;
				max = 18;
			};
			class MissileFlightTimeRot19: MissileFlightTimeRot1
			{
				maxangle = 351.5;
				max = 19;
			};
			class MissileFlightTimeRot20: MissileFlightTimeRot1
			{
				maxangle = 370;
				max = 20;
			};
			class Airport1
			{
				type = "vector";
				source = "airportCorner1";
				pos0[] = {0.5, 0.52999997};
				pos10[] = {1.08, 1.12};
			};
			class Airport2: Airport1
			{
				source = "airportCorner2";
			};
			class Airport3: Airport1
			{
				source = "airportCorner3";
			};
			class Airport4: Airport1
			{
				source = "airportCorner4";
			};
			class ILS_H
			{
				type = "ils";
				pos0[] = {0.5, 0.52999997};
				pos3[] = {0.67400002, 0.52999997};
			};
			class ILS_W: ILS_H
			{
				pos3[] = {0.5, 0.70700002};
			};
			class LarAmmoMax
			{
				type = "linear";
				source = "LarAmmoMax";
				sourcescale = 1;
				min = 0;
				max = 1;
				minpos[] = {0, 1};
				maxpos[] = {0, 0};
			};
			class LarAmmoMin: LarAmmoMax
			{
				source = "LarAmmoMin";
			};
			class LarTargetDist: LarAmmoMax
			{
				source = "LarTargetDist";
				sourcescale = 0.64999998;
			};
			class LarAmmoMGunMax
			{
				type = "rotational";
				source = "LarAmmoMax";
				sourcescale = 1;
				center[] = {0, 0};
				min = 0;
				max = 1;
				minangle = -180;
				maxangle = 180;
				aspectratio = 1.01724;
			};
			class LarAmmoMGunMin: LarAmmoMGunMax
			{
				source = "LarAmmoMin";
			};
		};
		class Draw
		{
			color[] = {0.15000001, 1, 0.15000001};
			alpha = 1;
			condition = "on-user3";
			class Horizont
			{
				cliptl[] = {0.1, 0.38};
				clipbr[] = {0.89999998, 0.77999997};
				condition = "1-(bomb+mgun+atmissile+aamissile+rocket)*activeSensorsOn";
				class Dimmed
				{
					class Level00
					{
						type = "line";
						width = 5;
						points[] =
						{
							{"Level0", {0.176, 0}, 1},
							{"Level0", {-0.176, 0}, 1},
							{}
						};
					};
					class Level2M00: Level00
					{
						type = "line";
						linetype = 0;
						points[] =
						{
							{"Level0", {0.22400001, 0}, 1},
							{"Level0", {0.18000001, 0}, 1}
						};
					};
					class VALM2_1_00
					{
						type = "text";
						source = "static";
						text = "0";
						align = "center";
						scale = 1;
						sourcescale = 1;
						pos[] = {"Level0", {0.2, -0.035999998}, 1};
						right[] = {"Level0", {0.23999999, -0.035999998}, 1};
						down[] = {"Level0", {0.2, -0.0040000002}, 1};
					};
					class Level2M10: Level00
					{
						type = "line";
						linetype = 0;
						points[] =
						{
							{"Level0", {0.22400001, -0.218519}, 1},
							{"Level0", {0.18000001, -0.218519}, 1}
						};
					};
					class VALM2_1_10
					{
						type = "text";
						source = "static";
						text = "10";
						align = "center";
						scale = 1;
						sourcescale = 1;
						pos[] = {"Level0", {0.2, -0.25451899}, 1};
						right[] = {"Level0", {0.23999999, -0.25451899}, 1};
						down[] = {"Level0", {0.2, -0.222519}, 1};
					};
					class Level2P10: Level00
					{
						type = "line";
						linetype = 2;
						points[] =
						{
							{"Level0", {0.22400001, 0.218519}, 1},
							{"Level0", {0.18000001, 0.218519}, 1}
						};
					};
					class VALP2_1_10
					{
						type = "text";
						source = "static";
						text = "-10";
						align = "center";
						scale = 1;
						sourcescale = 1;
						pos[] = {"Level0", {0.2, 0.182519}, 1};
						right[] = {"Level0", {0.23999999, 0.182519}, 1};
						down[] = {"Level0", {0.2, 0.21451899}, 1};
					};
					class Level2M20: Level00
					{
						type = "line";
						linetype = 0;
						points[] =
						{
							{"Level0", {0.22400001, -0.43703699}, 1},
							{"Level0", {0.18000001, -0.43703699}, 1}
						};
					};
					class VALM2_1_20
					{
						type = "text";
						source = "static";
						text = "20";
						align = "center";
						scale = 1;
						sourcescale = 1;
						pos[] = {"Level0", {0.2, -0.473037}, 1};
						right[] = {"Level0", {0.23999999, -0.473037}, 1};
						down[] = {"Level0", {0.2, -0.441037}, 1};
					};
					class Level2P20: Level00
					{
						type = "line";
						linetype = 2;
						points[] =
						{
							{"Level0", {0.22400001, 0.43703699}, 1},
							{"Level0", {0.18000001, 0.43703699}, 1}
						};
					};
					class VALP2_1_20
					{
						type = "text";
						source = "static";
						text = "-20";
						align = "center";
						scale = 1;
						sourcescale = 1;
						pos[] = {"Level0", {0.2, 0.40103701}, 1};
						right[] = {"Level0", {0.23999999, 0.40103701}, 1};
						down[] = {"Level0", {0.2, 0.43303701}, 1};
					};
					class Level2M30: Level00
					{
						type = "line";
						linetype = 0;
						points[] =
						{
							{"Level0", {0.22400001, -0.65555602}, 1},
							{"Level0", {0.18000001, -0.65555602}, 1}
						};
					};
					class VALM2_1_30
					{
						type = "text";
						source = "static";
						text = "30";
						align = "center";
						scale = 1;
						sourcescale = 1;
						pos[] = {"Level0", {0.2, -0.69155598}, 1};
						right[] = {"Level0", {0.23999999, -0.69155598}, 1};
						down[] = {"Level0", {0.2, -0.65955597}, 1};
					};
					class Level2P30: Level00
					{
						type = "line";
						linetype = 2;
						points[] =
						{
							{"Level0", {0.22400001, 0.65555602}, 1},
							{"Level0", {0.18000001, 0.65555602}, 1}
						};
					};
					class VALP2_1_30
					{
						type = "text";
						source = "static";
						text = "-30";
						align = "center";
						scale = 1;
						sourcescale = 1;
						pos[] = {"Level0", {0.2, 0.61955601}, 1};
						right[] = {"Level0", {0.23999999, 0.61955601}, 1};
						down[] = {"Level0", {0.2, 0.65155602}, 1};
					};
					class Level2M40: Level00
					{
						type = "line";
						linetype = 0;
						points[] =
						{
							{"Level0", {0.22400001, -0.87407398}, 1},
							{"Level0", {0.18000001, -0.87407398}, 1}
						};
					};
					class VALM2_1_40
					{
						type = "text";
						source = "static";
						text = "40";
						align = "center";
						scale = 1;
						sourcescale = 1;
						pos[] = {"Level0", {0.2, -0.910074}, 1};
						right[] = {"Level0", {0.23999999, -0.910074}, 1};
						down[] = {"Level0", {0.2, -0.87807399}, 1};
					};
					class Level2P40: Level00
					{
						type = "line";
						linetype = 2;
						points[] =
						{
							{"Level0", {0.22400001, 0.87407398}, 1},
							{"Level0", {0.18000001, 0.87407398}, 1}
						};
					};
					class VALP2_1_40
					{
						type = "text";
						source = "static";
						text = "-40";
						align = "center";
						scale = 1;
						sourcescale = 1;
						pos[] = {"Level0", {0.2, 0.83807403}, 1};
						right[] = {"Level0", {0.23999999, 0.83807403}, 1};
						down[] = {"Level0", {0.2, 0.87007397}, 1};
					};
					class Level2M50: Level00
					{
						type = "line";
						linetype = 0;
						points[] =
						{
							{"Level0", {0.22400001, -1.09259}, 1},
							{"Level0", {0.18000001, -1.09259}, 1}
						};
					};
					class VALM2_1_50
					{
						type = "text";
						source = "static";
						text = "50";
						align = "center";
						scale = 1;
						sourcescale = 1;
						pos[] = {"Level0", {0.2, -1.12859}, 1};
						right[] = {"Level0", {0.23999999, -1.12859}, 1};
						down[] = {"Level0", {0.2, -1.09659}, 1};
					};
					class Level2P50: Level00
					{
						type = "line";
						linetype = 2;
						points[] =
						{
							{"Level0", {0.22400001, 1.09259}, 1},
							{"Level0", {0.18000001, 1.09259}, 1}
						};
					};
					class VALP2_1_50
					{
						type = "text";
						source = "static";
						text = "-50";
						align = "center";
						scale = 1;
						sourcescale = 1;
						pos[] = {"Level0", {0.2, 1.05659}, 1};
						right[] = {"Level0", {0.23999999, 1.05659}, 1};
						down[] = {"Level0", {0.2, 1.08859}, 1};
					};
					class Level2M60: Level00
					{
						type = "line";
						linetype = 0;
						points[] =
						{
							{"Level0", {0.22400001, -1.31111}, 1},
							{"Level0", {0.18000001, -1.31111}, 1}
						};
					};
					class VALM2_1_60
					{
						type = "text";
						source = "static";
						text = "60";
						align = "center";
						scale = 1;
						sourcescale = 1;
						pos[] = {"Level0", {0.2, -1.34711}, 1};
						right[] = {"Level0", {0.23999999, -1.34711}, 1};
						down[] = {"Level0", {0.2, -1.31511}, 1};
					};
					class Level2P60: Level00
					{
						type = "line";
						linetype = 2;
						points[] =
						{
							{"Level0", {0.22400001, 1.31111}, 1},
							{"Level0", {0.18000001, 1.31111}, 1}
						};
					};
					class VALP2_1_60
					{
						type = "text";
						source = "static";
						text = "-60";
						align = "center";
						scale = 1;
						sourcescale = 1;
						pos[] = {"Level0", {0.2, 1.27511}, 1};
						right[] = {"Level0", {0.23999999, 1.27511}, 1};
						down[] = {"Level0", {0.2, 1.30711}, 1};
					};
					class Level2M70: Level00
					{
						type = "line";
						linetype = 0;
						points[] =
						{
							{"Level0", {0.22400001, -1.5296299}, 1},
							{"Level0", {0.18000001, -1.5296299}, 1}
						};
					};
					class VALM2_1_70
					{
						type = "text";
						source = "static";
						text = "70";
						align = "center";
						scale = 1;
						sourcescale = 1;
						pos[] = {"Level0", {0.2, -1.56563}, 1};
						right[] = {"Level0", {0.23999999, -1.56563}, 1};
						down[] = {"Level0", {0.2, -1.53363}, 1};
					};
					class Level2P70: Level00
					{
						type = "line";
						linetype = 2;
						points[] =
						{
							{"Level0", {0.22400001, 1.5296299}, 1},
							{"Level0", {0.18000001, 1.5296299}, 1}
						};
					};
					class VALP2_1_70
					{
						type = "text";
						source = "static";
						text = "-70";
						align = "center";
						scale = 1;
						sourcescale = 1;
						pos[] = {"Level0", {0.2, 1.4936301}, 1};
						right[] = {"Level0", {0.23999999, 1.4936301}, 1};
						down[] = {"Level0", {0.2, 1.52563}, 1};
					};
					class Level2M80: Level00
					{
						type = "line";
						linetype = 0;
						points[] =
						{
							{"Level0", {0.22400001, -1.74815}, 1},
							{"Level0", {0.18000001, -1.74815}, 1}
						};
					};
					class VALM2_1_80
					{
						type = "text";
						source = "static";
						text = "80";
						align = "center";
						scale = 1;
						sourcescale = 1;
						pos[] = {"Level0", {0.2, -1.78415}, 1};
						right[] = {"Level0", {0.23999999, -1.78415}, 1};
						down[] = {"Level0", {0.2, -1.7521501}, 1};
					};
					class Level2P80: Level00
					{
						type = "line";
						linetype = 2;
						points[] =
						{
							{"Level0", {0.22400001, 1.74815}, 1},
							{"Level0", {0.18000001, 1.74815}, 1}
						};
					};
					class VALP2_1_80
					{
						type = "text";
						source = "static";
						text = "-80";
						align = "center";
						scale = 1;
						sourcescale = 1;
						pos[] = {"Level0", {0.2, 1.71215}, 1};
						right[] = {"Level0", {0.23999999, 1.71215}, 1};
						down[] = {"Level0", {0.2, 1.74415}, 1};
					};
				};
				class BankDetailed
				{
					condition = "1-(bomb+mgun+atmissile+aamissile+rocket+missilelocked + missilelocking+activeSensorsOn)";
					class Level00
					{
						type = "line";
						width = 5;
						points[] =
						{
							{"PlaneOrientation", {-0.144889, 0.039492201}, 1},
							{"PlaneOrientation", {-0.164207, 0.044757899}, 1},
							{},
							{"PlaneOrientation", {-0.129904, 0.076293103}, 1},
							{"PlaneOrientation", {-0.164545, 0.096637897}, 1},
							{},
							{"PlaneOrientation", {-0.106066, 0.107895}, 1},
							{"PlaneOrientation", {-0.120208, 0.122281}, 1},
							{},
							{"PlaneOrientation", {-0.075000003, 0.132144}, 1},
							{"PlaneOrientation", {-0.094999999, 0.167382}, 1},
							{},
							{"PlaneOrientation", {0.144889, 0.039492201}, 1},
							{"PlaneOrientation", {0.164207, 0.044757798}, 1},
							{},
							{"PlaneOrientation", {0.129904, 0.076293103}, 1},
							{"PlaneOrientation", {0.164545, 0.096637897}, 1},
							{},
							{"PlaneOrientation", {0.106066, 0.107895}, 1},
							{"PlaneOrientation", {0.120208, 0.122281}, 1},
							{},
							{"PlaneOrientation", {0.075000003, 0.132144}, 1},
							{"PlaneOrientation", {0.094999999, 0.167382}, 1},
							{}
						};
					};
				};
			};
			class PlaneOrientationCrosshair
			{
				type = "line";
				width = 3;
				points[] =
				{
					{"HorizonBankInverted", {-0.1375, 0}, 1},
					{"HorizonBankInverted", {-0.041666701, 0}, 1},
					{},
					{"HorizonBankInverted", {-0.083333299, 0}, 1},
					{"HorizonBankInverted", {-0.083333299, -0.025}, 1},
					{},
					{"HorizonBankInverted", {0.041666701, 0}, 1},
					{"HorizonBankInverted", {0.1375, 0}, 1},
					{},
					{"HorizonBankInverted", {0.083333299, 0}, 1},
					{"HorizonBankInverted", {0.083333299, -0.025}, 1},
					{},
					{"HorizonBankInverted", {-0, 0.033333302}, 1},
					{"HorizonBankInverted", {-0, 0.075000003}, 1},
					{},
					{"PlaneOrientation", {-0.17083301, 0}, 1},
					{"PlaneOrientation", {-0.145833, 0}, 1},
					{},
					{"PlaneOrientation", {0.145833, 0}, 1},
					{"PlaneOrientation", {0.17083301, 0}, 1},
					{}
				};
			};
			class GunCross
			{
				condition = "1-mgun*impactDistance*(altitudeAGL>=5)";
				class Cross
				{
					type = "line";
					width = 3;
					points[] =
					{
						{"PlaneOrientation", {0, -0.029999999}, 1},
						{"PlaneOrientation", {0, -0.0099999998}, 1},
						{},
						{"PlaneOrientation", {0, 0.029999999}, 1},
						{"PlaneOrientation", {0, 0.0099999998}, 1},
						{},
						{"PlaneOrientation", {-0.029999999, 0}, 1},
						{"PlaneOrientation", {-0.0099999998, 0}, 1},
						{},
						{"PlaneOrientation", {0.029999999, 0}, 1},
						{"PlaneOrientation", {0.0099999998, 0}, 1},
						{}
					};
				};
			};
			class MissileLocked
			{
				condition = "missilelocked";
				class LaunchReady
				{
					type = "text";
					source = "static";
					text = "ПР";
					align = "center";
					scale = 1;
					pos[] = {{0.5, "0.49+0.19"}, 1};
					right[] = {{0.57999998, "0.49+0.19"}, 1};
					down[] = {{0.5, 0.75}, 1};
				};
			};
			class MissileLocking
			{
				condition = "missilelocking";
				blinkingpattern[] = {0.2, 0.5};
				blinkingstartson = 1;
				class LaunchReady
				{
					type = "text";
					source = "static";
					text = "ПР";
					align = "center";
					scale = 1;
					pos[] = {{0.5, "0.49+0.19"}, 1};
					right[] = {{0.57999998, "0.49+0.19"}, 1};
					down[] = {{0.5, 0.75}, 1};
				};
			};
			class SpeedNumber0
			{
				type = "text";
				source = "static";
				text = "0";
				align = "left";
				scale = 1;
				pos[] = {{0.31, "0.09+0.19"}, 1};
				right[] = {{0.375, "0.09+0.19"}, 1};
				down[] = {{0.31, 0.34999999}, 1};
			};
			class SpeedNumber: SpeedNumber0
			{
				source = "speed";
				sourcescale = 0.36000001;
				pos[] = {{0.27500001, "0.09+0.19"}, 1};
				right[] = {{0.34, "0.09+0.19"}, 1};
				down[] = {{0.27500001, 0.34999999}, 1};
			};
			class AccelerationLine
			{
				type = "line";
				width = 4;
				points[] =
				{
					{{0.22, 0.34999999}, 1},
					{{0.28999999, 0.34999999}, 1}
				};
			};
			class Acceleration0Group
			{
				condition = "1-abs(gmeterZ)";
				class Acceleration
				{
					type = "line";
					width = 2;
					points[] =
					{
						{{0.249, 0.36199999}, 1},
						{{0.255, 0.34999999}, 1},
						{{0.26100001, 0.36199999}, 1},
						{{0.249, 0.36199999}, 1}
					};
				};
			};
			class AccelerationPlusGroup
			{
				condition = "gmeterZ>=0.5";
				class Acceleration
				{
					type = "line";
					width = 2;
					points[] =
					{
						{{0.27900001, 0.36199999}, 1},
						{{0.285, 0.34999999}, 1},
						{{0.29100001, 0.36199999}, 1},
						{{0.27900001, 0.36199999}, 1}
					};
				};
			};
			class AccelerationMinusGroup
			{
				condition = "gmeterZ<=-0.5";
				class Acceleration
				{
					type = "line";
					width = 2;
					points[] =
					{
						{{0.219, 0.36199999}, 1},
						{{0.22499999, 0.34999999}, 1},
						{{0.23100001, 0.36199999}, 1},
						{{0.219, 0.36199999}, 1}
					};
				};
			};
			class AltitudeNumber0
			{
				type = "text";
				source = "static";
				text = "0";
				align = "left";
				scale = 1;
				pos[] = {{0.81999999, "0.09+0.19"}, 1};
				right[] = {{0.88499999, "0.09+0.19"}, 1};
				down[] = {{0.81999999, 0.34999999}, 1};
			};
			class AltitudeNumber: AltitudeNumber0
			{
				source = "altitudeASL";
				sourcescale = 0.1;
				sourcelength = 1;
				pos[] = {{0.78500003, "0.09+0.19"}, 1};
				right[] = {{0.85000002, "0.09+0.19"}, 1};
				down[] = {{0.78500003, 0.34999999}, 1};
			};
			class RadarOnGroup
			{
				condition = "activeSensorsOn";
				class RadarText
				{
					type = "text";
					source = "static";
					text = "РЛ";
					align = "left";
					scale = 1;
					pos[] = {{0.18000001, 0.44999999}, 1};
					right[] = {{0.23, 0.44999999}, 1};
					down[] = {{0.18000001, 0.5}, 1};
				};
			};
			class PylonGroup
			{
				type = "group";
				condition = "bomb+mgun+atmissile+aamissile+rocket";
				class Pylon1
				{
					condition = "1-pylonSelected1";
					class PylonLine
					{
						type = "line";
						width = 6;
						points[] =
						{
							{{0.2265, 0.78}, 1},
							{{0.2565, 0.78}, 1}
						};
					};
				};
				class Pylon1Selected
				{
					condition = "pylonSelected1";
					class PylonLine
					{
						type = "line";
						width = 6;
						points[] =
						{
							{{0.2265, 0.745}, 1},
							{{0.2565, 0.745}, 1}
						};
					};
				};
				class Pylon3
				{
					condition = "1-pylonSelected3";
					class PylonLine
					{
						type = "line";
						width = 6;
						points[] =
						{
							{{0.2735, 0.78}, 1},
							{{0.3035, 0.78}, 1}
						};
					};
				};
				class Pylon3Selected
				{
					condition = "pylonSelected3";
					class PylonLine
					{
						type = "line";
						width = 6;
						points[] =
						{
							{{0.2735, 0.745}, 1},
							{{0.3035, 0.745}, 1}
						};
					};
				};
				class Pylon5
				{
					condition = "1-pylonSelected5";
					class PylonLine
					{
						type = "line";
						width = 6;
						points[] =
						{
							{{0.3205, 0.78}, 1},
							{{0.3505, 0.78}, 1}
						};
					};
				};
				class Pylon5Selected
				{
					condition = "pylonSelected5";
					class PylonLine
					{
						type = "line";
						width = 6;
						points[] =
						{
							{{0.3205, 0.745}, 1},
							{{0.3505, 0.745}, 1}
						};
					};
				};
				class Pylon7
				{
					condition = "1-pylonSelected7";
					class PylonLine
					{
						type = "line";
						width = 6;
						points[] =
						{
							{{0.3675, 0.78}, 1},
							{{0.3975, 0.78}, 1}
						};
					};
				};
				class Pylon7Selected
				{
					condition = "pylonSelected7";
					class PylonLine
					{
						type = "line";
						width = 6;
						points[] =
						{
							{{0.3675, 0.745}, 1},
							{{0.3975, 0.745}, 1}
						};
					};
				};
				class Pylon9
				{
					condition = "1-pylonSelected9";
					class PylonLine
					{
						type = "line";
						width = 6;
						points[] =
						{
							{{0.4145, 0.78}, 1},
							{{0.4445, 0.78}, 1}
						};
					};
				};
				class Pylon9Selected
				{
					condition = "pylonSelected9";
					class PylonLine
					{
						type = "line";
						width = 6;
						points[] =
						{
							{{0.4145, 0.745}, 1},
							{{0.4445, 0.745}, 1}
						};
					};
				};
				class Pylon11
				{
					condition = "1-pylonSelected11";
					class PylonLine
					{
						type = "line";
						width = 6;
						points[] =
						{
							{{0.4615, 0.78}, 1},
							{{0.4915, 0.78}, 1}
						};
					};
				};
				class Pylon11Selected
				{
					condition = "pylonSelected11";
					class PylonLine
					{
						type = "line";
						width = 6;
						points[] =
						{
							{{0.4615, 0.745}, 1},
							{{0.4915, 0.745}, 1}
						};
					};
				};
				class Pylon12
				{
					condition = "1-pylonSelected12";
					class PylonLine
					{
						type = "line";
						width = 6;
						points[] =
						{
							{{0.5085, 0.78}, 1},
							{{0.5385, 0.78}, 1}
						};
					};
				};
				class Pylon12Selected
				{
					condition = "pylonSelected12";
					class PylonLine
					{
						type = "line";
						width = 6;
						points[] =
						{
							{{0.5085, 0.745}, 1},
							{{0.5385, 0.745}, 1}
						};
					};
				};
				class Pylon10
				{
					condition = "1-pylonSelected10";
					class PylonLine
					{
						type = "line";
						width = 6;
						points[] =
						{
							{{0.5555, 0.78}, 1},
							{{0.5855, 0.78}, 1}
						};
					};
				};
				class Pylon10Selected
				{
					condition = "pylonSelected10";
					class PylonLine
					{
						type = "line";
						width = 6;
						points[] =
						{
							{{0.5555, 0.745}, 1},
							{{0.5855, 0.745}, 1}
						};
					};
				};
				class Pylon8
				{
					condition = "1-pylonSelected8";
					class PylonLine
					{
						type = "line";
						width = 6;
						points[] =
						{
							{{0.6025, 0.78}, 1},
							{{0.6325, 0.78}, 1}
						};
					};
				};
				class Pylon8Selected
				{
					condition = "pylonSelected8";
					class PylonLine
					{
						type = "line";
						width = 6;
						points[] =
						{
							{{0.6025, 0.745}, 1},
							{{0.6325, 0.745}, 1}
						};
					};
				};
				class Pylon6
				{
					condition = "1-pylonSelected6";
					class PylonLine
					{
						type = "line";
						width = 6;
						points[] =
						{
							{{0.6495, 0.78}, 1},
							{{0.6795, 0.78}, 1}
						};
					};
				};
				class Pylon6Selected
				{
					condition = "pylonSelected6";
					class PylonLine
					{
						type = "line";
						width = 6;
						points[] =
						{
							{{0.6495, 0.745}, 1},
							{{0.6795, 0.745}, 1}
						};
					};
				};
				class Pylon4
				{
					condition = "1-pylonSelected4";
					class PylonLine
					{
						type = "line";
						width = 6;
						points[] =
						{
							{{0.6965, 0.78}, 1},
							{{0.7265, 0.78}, 1}
						};
					};
				};
				class Pylon4Selected
				{
					condition = "pylonSelected4";
					class PylonLine
					{
						type = "line";
						width = 6;
						points[] =
						{
							{{0.6965, 0.745}, 1},
							{{0.7265, 0.745}, 1}
						};
					};
				};
				class Pylon2
				{
					condition = "1-pylonSelected2";
					class PylonLine
					{
						type = "line";
						width = 6;
						points[] =
						{
							{{0.7435, 0.78}, 1},
							{{0.7735, 0.78}, 1}
						};
					};
				};
				class Pylon2Selected
				{
					condition = "pylonSelected2";
					class PylonLine
					{
						type = "line";
						width = 6;
						points[] =
						{
							{{0.7435, 0.745}, 1},
							{{0.7735, 0.745}, 1}
						};
					};
				};
				class PylonName1
				{
					type = "pylonicon";
					pos[] = {{0.74, 0.73}, 1};
					pylon = 1;
					name = "rhs_rus_ammoname";
				};
				class PylonName2: PylonName1
				{
					pylon = 2;
				};
				class PylonName3: PylonName1
				{
					pylon = 3;
				};
				class PylonName4: PylonName1
				{
					pylon = 4;
				};
				class PylonName5: PylonName1
				{
					pylon = 5;
				};
				class PylonName6: PylonName1
				{
					pylon = 6;
				};
				class PylonName7: PylonName1
				{
					pylon = 7;
				};
				class PylonName8: PylonName1
				{
					pylon = 8;
				};
				class PylonName9: PylonName1
				{
					pylon = 9;
				};
				class PylonName10: PylonName1
				{
					pylon = 10;
				};
				class PylonName11: PylonName1
				{
					pylon = 11;
				};
				class PylonName12: PylonName1
				{
					pylon = 12;
				};
			};
			class ILS
			{
				condition = "ils";
				class Glideslope
				{
					cliptl[] = {0, 0};
					clipbr[] = {1, 1};
					class ILS
					{
						type = "line";
						points[] =
						{
							{"ILS_W", {-0.23999999, 0}, 1},
							{"ILS_W", {0.23999999, 0}, 1},
							{},
							{"ILS_W", {-0.23999999, -0.0244138}, 1},
							{"ILS_W", {-0.23999999, 0.0244138}, 1},
							{},
							{"ILS_W", {-0.12, -0.018310299}, 1},
							{"ILS_W", {-0.12, 0.018310299}, 1},
							{},
							{"ILS_W", {0, -0.0244138}, 1},
							{"ILS_W", {0, 0.0244138}, 1},
							{},
							{"ILS_W", {0.12, -0.018310299}, 1},
							{"ILS_W", {0.12, 0.018310299}, 1},
							{},
							{"ILS_W", {0.23999999, -0.0244138}, 1},
							{"ILS_W", {0.23999999, 0.0244138}, 1},
							{},
							{"ILS_H", {0, -0.244138}, 1},
							{"ILS_H", {0, 0.244138}, 1},
							{},
							{"ILS_H", {-0.024, -0.244138}, 1},
							{"ILS_H", {0.024, -0.244138}, 1},
							{},
							{"ILS_H", {-0.017999999, -0.122069}, 1},
							{"ILS_H", {0.017999999, -0.122069}, 1},
							{},
							{"ILS_H", {-0.024, 0}, 1},
							{"ILS_H", {0.024, 0}, 1},
							{},
							{"ILS_H", {-0.017999999, 0.122069}, 1},
							{"ILS_H", {0.017999999, 0.122069}, 1},
							{},
							{"ILS_H", {-0.024, 0.244138}, 1},
							{"ILS_H", {0.024, 0.244138}, 1}
						};
					};
					class airport
					{
						type = "line";
						points[] =
						{
							{"airport1", 1},
							{"airport2", 1},
							{"airport4", 1},
							{"airport3", 1},
							{"airport1", 1}
						};
					};
				};
			};
			class HeadingArrow
			{
				type = "line";
				width = 3;
				points[] =
				{
					{{0.47999999, 0.36500001}, 1},
					{{0.5, 0.345}, 1},
					{{0.51999998, 0.36500001}, 1},
					{{0.47999999, 0.36500001}, 1}
				};
			};
			class HeadingLine
			{
				type = "line";
				width = 4;
				points[] =
				{
					{{0.34999999, 0.34}, 1},
					{{0.64999998, 0.34}, 1}
				};
			};
			class HeadingScale
			{
				type = "scale";
				horizontal = 1;
				source = "heading";
				sourcescale = 0.1;
				width = 4;
				nevereatseaweed = 0;
				refreshrate = 0.1;
				top = 0.34999999;
				center = 0.5;
				bottom = 0.64999998;
				linexleft = 0.338;
				lineyright = 0.32800001;
				linexleftmajor = 0.338;
				lineyrightmajor = 0.31799999;
				majorlineeach = 2;
				numbereach = 2;
				step = 0.5;
				stepsize = 0.052631602;
				align = "center";
				scale = 1;
				pos[] = {0.34999999, 0.27000001};
				right[] = {0.40000001, 0.27000001};
				down[] = {0.34999999, 0.31};
			};
			class MarchGroup
			{
				condition = "1-(bomb+mgun+atmissile+aamissile+rocket)";
				class MarchText
				{
					type = "text";
					source = "static";
					text = "МРШ";
					scale = 1;
					sourcescale = 1;
					align = "center";
					pos[] = {{0.18000001, 0.75}, 1};
					right[] = {{0.23, 0.75}, 1};
					down[] = {{0.18000001, 0.80000001}, 1};
				};
				class SpeedNumber0
				{
					type = "text";
					source = "WPDist";
					sourcescale = 0.001;
					sourceprecision = 1;
					align = "center";
					scale = 1;
					pos[] = {{0.5, 0.75}, 1};
					right[] = {{0.55000001, 0.75}, 1};
					down[] = {{0.5, 0.80000001}, 1};
				};
				class WP
				{
					condition = "wpvalid";
					class shape
					{
						type = "line";
						width = 4;
						points[] =
						{
							{"WPPoint", {0, -0.040689699}, 1},
							{"WPPoint", {0.0069439998, -0.040071201}, 1},
							{"WPPoint", {0.01368, -0.0382361}, 1},
							{"WPPoint", {0.02, -0.035237201}, 1},
							{"WPPoint", {0.025712, -0.031168301}, 1},
							{"WPPoint", {0.03064, -0.0261553}, 1},
							{"WPPoint", {0.034639999, -0.020344799}, 1},
							{"WPPoint", {0.037588, -0.0139159}, 1},
							{"WPPoint", {0.039391998, -0.0070637199}, 1},
							{"WPPoint", {0.039999999, 0}, 1},
							{"WPPoint", {0.039391998, 0.0070637199}, 1},
							{"WPPoint", {0.037588, 0.0139159}, 1},
							{"WPPoint", {0.034639999, 0.020344799}, 1},
							{"WPPoint", {0.03064, 0.0261553}, 1},
							{"WPPoint", {0.025712, 0.031168301}, 1},
							{"WPPoint", {0.02, 0.035237201}, 1},
							{"WPPoint", {0.01368, 0.0382361}, 1},
							{"WPPoint", {0.0069439998, 0.040071201}, 1},
							{"WPPoint", {0, 0.040689699}, 1},
							{"WPPoint", {-0.0069439998, 0.040071201}, 1},
							{"WPPoint", {-0.01368, 0.0382361}, 1},
							{"WPPoint", {-0.02, 0.035237201}, 1},
							{"WPPoint", {-0.025712, 0.031168301}, 1},
							{"WPPoint", {-0.03064, 0.0261553}, 1},
							{"WPPoint", {-0.034639999, 0.020344799}, 1},
							{"WPPoint", {-0.037588, 0.0139159}, 1},
							{"WPPoint", {-0.039391998, 0.0070637199}, 1},
							{"WPPoint", {-0.039999999, 0}, 1},
							{"WPPoint", {-0.039391998, -0.0070637199}, 1},
							{"WPPoint", {-0.037588, -0.0139159}, 1},
							{"WPPoint", {-0.034639999, -0.020344799}, 1},
							{"WPPoint", {-0.03064, -0.0261553}, 1},
							{"WPPoint", {-0.025712, -0.031168301}, 1},
							{"WPPoint", {-0.02, -0.035237201}, 1},
							{"WPPoint", {-0.01368, -0.0382361}, 1},
							{"WPPoint", {-0.0069439998, -0.040071201}, 1},
							{"WPPoint", {0, -0.040689699}, 1},
							{}
						};
					};
				};
			};
			class HelmetModeGroup
			{
				condition = "user2*(bomb+mgun+atmissile+aamissile+rocket)";
				class HelmetText
				{
					type = "text";
					source = "static";
					text = "ШЛМ";
					scale = 1;
					sourcescale = 1;
					align = "center";
					pos[] = {{0.18000001, 0.75}, 1};
					right[] = {{0.23, 0.75}, 1};
					down[] = {{0.18000001, 0.80000001}, 1};
				};
				class BWBText
				{
					type = "text";
					source = "static";
					text = "БВБ";
					scale = 1;
					sourcescale = 1;
					align = "center";
					pos[] = {{0.18000001, 0.79000002}, 1};
					right[] = {{0.23, 0.79000002}, 1};
					down[] = {{0.18000001, 0.83999997}, 1};
				};
			};
			class MGun
			{
				condition = "mgun";
				class AmmoBox
				{
					type = "line";
					width = 3;
					points[] =
					{
						{{0.75700003, 0.74800003}, 1},
						{{0.75700003, 0.78200001}, 1},
						{{0.72299999, 0.78200001}, 1},
						{{0.72299999, 0.74800003}, 1},
						{{0.75700003, 0.74800003}, 1},
						{}
					};
				};
				class Full
				{
					condition = "ammo>=113";
					class AmmoText
					{
						type = "text";
						source = "static";
						text = "4";
						scale = 1;
						sourcescale = 1;
						align = "center";
						pos[] = {{0.74000001, 0.745}, 1};
						right[] = {{0.78500003, 0.745}, 1};
						down[] = {{0.74000001, 0.79000002}, 1};
					};
				};
				class AlmostFull
				{
					condition = "(ammo>=75)*(ammo<=112)";
					class AmmoText
					{
						type = "text";
						source = "static";
						text = "3";
						scale = 1;
						sourcescale = 1;
						align = "center";
						pos[] = {{0.74000001, 0.74000001}, 1};
						right[] = {{0.78500003, 0.74000001}, 1};
						down[] = {{0.74000001, 0.78500003}, 1};
					};
				};
				class Half
				{
					condition = "(ammo>=38)*(ammo<=74)";
					class AmmoText
					{
						type = "text";
						source = "static";
						text = "2";
						scale = 1;
						sourcescale = 1;
						align = "center";
						pos[] = {{0.74000001, 0.74000001}, 1};
						right[] = {{0.78500003, 0.74000001}, 1};
						down[] = {{0.74000001, 0.78500003}, 1};
					};
				};
				class AlmostEmpty
				{
					condition = "(ammo>=1)*(ammo<=37)";
					class AmmoText
					{
						type = "text";
						source = "static";
						text = "1";
						scale = 1;
						sourcescale = 1;
						align = "center";
						pos[] = {{0.74000001, 0.745}, 1};
						right[] = {{0.78500003, 0.745}, 1};
						down[] = {{0.74000001, 0.79000002}, 1};
					};
				};
				class Empty
				{
					condition = "ammo<=0";
					class AmmoText
					{
						type = "text";
						source = "static";
						text = "0";
						scale = 1;
						sourcescale = 1;
						align = "center";
						pos[] = {{0.74000001, 0.745}, 1};
						right[] = {{0.78500003, 0.745}, 1};
						down[] = {{0.74000001, 0.79000002}, 1};
					};
				};
				class CrossCondition
				{
					condition = "impactDistance*(altitudeAGL>=5)";
					class Cross
					{
						type = "line";
						width = 3;
						points[] =
						{
							{"ImpactPointRelative", {0, -0.025431}, 1},
							{"ImpactPointRelative", {0, -0.0152586}, 1},
							{},
							{"ImpactPointRelative", {0, 0.025431}, 1},
							{"ImpactPointRelative", {0, 0.0152586}, 1},
							{},
							{"ImpactPointRelative", {-0.025, 0}, 1},
							{"ImpactPointRelative", {-0.015, 0}, 1},
							{},
							{"ImpactPointRelative", {0.025, 0}, 1},
							{"ImpactPointRelative", {0.015, 0}, 1},
							{},
							{"ImpactPointRelative", {0, -0.0020000001}, 1},
							{"ImpactPointRelative", {0, 0.0020000001}, 1},
							{},
							{"ImpactPointRelative", {-0.0020000001, 0}, 1},
							{"ImpactPointRelative", {0.0020000001, 0}, 1},
							{}
						};
					};
					class Circle
					{
						type = "line";
						width = 4;
						points[] =
						{
							{"ImpactPointRelative", {0, -0.0260414}, 1},
							{"ImpactPointRelative", {0, -0.032551698}, 1},
							{"MissileFlightTimeRot1", {0, 0.032000002}, 1, "ImpactPointRelative", 1},
							{"MissileFlightTimeRot2", {0, 0.032000002}, 1, "ImpactPointRelative", 1},
							{"MissileFlightTimeRot3", {0, 0.032000002}, 1, "ImpactPointRelative", 1},
							{"MissileFlightTimeRot4", {0, 0.032000002}, 1, "ImpactPointRelative", 1},
							{"MissileFlightTimeRot5", {0, 0.032000002}, 1, "ImpactPointRelative", 1},
							{"MissileFlightTimeRot6", {0, 0.032000002}, 1, "ImpactPointRelative", 1},
							{"MissileFlightTimeRot7", {0, 0.032000002}, 1, "ImpactPointRelative", 1},
							{"MissileFlightTimeRot8", {0, 0.032000002}, 1, "ImpactPointRelative", 1},
							{"MissileFlightTimeRot9", {0, 0.032000002}, 1, "ImpactPointRelative", 1},
							{"MissileFlightTimeRot10", {0, 0.032000002}, 1, "ImpactPointRelative", 1},
							{"MissileFlightTimeRot11", {0, 0.032000002}, 1, "ImpactPointRelative", 1},
							{"MissileFlightTimeRot12", {0, 0.032000002}, 1, "ImpactPointRelative", 1},
							{"MissileFlightTimeRot13", {0, 0.032000002}, 1, "ImpactPointRelative", 1},
							{"MissileFlightTimeRot14", {0, 0.032000002}, 1, "ImpactPointRelative", 1},
							{"MissileFlightTimeRot15", {0, 0.032000002}, 1, "ImpactPointRelative", 1},
							{"MissileFlightTimeRot16", {0, 0.032000002}, 1, "ImpactPointRelative", 1},
							{"MissileFlightTimeRot17", {0, 0.032000002}, 1, "ImpactPointRelative", 1},
							{"MissileFlightTimeRot18", {0, 0.032000002}, 1, "ImpactPointRelative", 1},
							{"MissileFlightTimeRot19", {0, 0.032000002}, 1, "ImpactPointRelative", 1},
							{"MissileFlightTimeRot20", {0, 0.032000002}, 1, "ImpactPointRelative", 1},
							{"MissileFlightTimeRot20", {0, 0.025599999}, 1, "ImpactPointRelative", 1}
						};
					};
				};
			};
			class BombCrosshairGroup
			{
				type = "group";
				condition = "bomb+rocket*impactDistance";
				class BombCrosshair
				{
					type = "line";
					width = 4;
					points[] =
					{
						{"ImpactPoint", {0, -0.040689699}, 1},
						{"ImpactPoint", {0.0069439998, -0.040071201}, 1},
						{"ImpactPoint", {0.01368, -0.0382361}, 1},
						{"ImpactPoint", {0.02, -0.035237201}, 1},
						{"ImpactPoint", {0.025712, -0.031168301}, 1},
						{"ImpactPoint", {0.03064, -0.0261553}, 1},
						{"ImpactPoint", {0.034639999, -0.020344799}, 1},
						{"ImpactPoint", {0.037588, -0.0139159}, 1},
						{"ImpactPoint", {0.039391998, -0.0070637199}, 1},
						{"ImpactPoint", {0.039999999, 0}, 1},
						{"ImpactPoint", {0.039391998, 0.0070637199}, 1},
						{"ImpactPoint", {0.037588, 0.0139159}, 1},
						{"ImpactPoint", {0.034639999, 0.020344799}, 1},
						{"ImpactPoint", {0.03064, 0.0261553}, 1},
						{"ImpactPoint", {0.025712, 0.031168301}, 1},
						{"ImpactPoint", {0.02, 0.035237201}, 1},
						{"ImpactPoint", {0.01368, 0.0382361}, 1},
						{"ImpactPoint", {0.0069439998, 0.040071201}, 1},
						{"ImpactPoint", {0, 0.040689699}, 1},
						{"ImpactPoint", {-0.0069439998, 0.040071201}, 1},
						{"ImpactPoint", {-0.01368, 0.0382361}, 1},
						{"ImpactPoint", {-0.02, 0.035237201}, 1},
						{"ImpactPoint", {-0.025712, 0.031168301}, 1},
						{"ImpactPoint", {-0.03064, 0.0261553}, 1},
						{"ImpactPoint", {-0.034639999, 0.020344799}, 1},
						{"ImpactPoint", {-0.037588, 0.0139159}, 1},
						{"ImpactPoint", {-0.039391998, 0.0070637199}, 1},
						{"ImpactPoint", {-0.039999999, 0}, 1},
						{"ImpactPoint", {-0.039391998, -0.0070637199}, 1},
						{"ImpactPoint", {-0.037588, -0.0139159}, 1},
						{"ImpactPoint", {-0.034639999, -0.020344799}, 1},
						{"ImpactPoint", {-0.03064, -0.0261553}, 1},
						{"ImpactPoint", {-0.025712, -0.031168301}, 1},
						{"ImpactPoint", {-0.02, -0.035237201}, 1},
						{"ImpactPoint", {-0.01368, -0.0382361}, 1},
						{"ImpactPoint", {-0.0069439998, -0.040071201}, 1},
						{"ImpactPoint", {0, -0.040689699}, 1},
						{},
						{},
						{"ImpactPoint", {0, 0.0049999999}, 1},
						{"ImpactPoint", {0.0049999999, -0}, 1},
						{"ImpactPoint", {0, -0.0049999999}, 1},
						{"ImpactPoint", {-0.0049999999, -0}, 1},
						{"ImpactPoint", {0, 0.0049999999}, 1}
					};
				};
			};
			class AAMissilesGroup
			{
				type = "group";
				condition = "aamissile";
				class PPSGroup
				{
					condition = "1";
					class GText
					{
						type = "text";
						source = "static";
						text = "ППС";
						align = "left";
						scale = 1;
						pos[] = {{0.18000001, 0.38999999}, 1};
						right[] = {{0.23, 0.38999999}, 1};
						down[] = {{0.18000001, 0.44}, 1};
					};
				};
				class ZPSGroup: PPSGroup
				{
					condition = "0";
					class GText: GText
					{
						text = "ЗПС";
					};
				};
			};
			class TargetDiamond
			{
				class shape
				{
					type = "line";
					width = 4;
					points[] =
					{
						{"Target", 1, "Limit0109", 1, {0, -0.015}, 1},
						{"Target", 1, "Limit0109", 1, {-0.0074999998, 0}, 1},
						{"Target", 1, "Limit0109", 1, {0, 0.0125}, 1},
						{"Target", 1, "Limit0109", 1, {0.0074999998, 0}, 1},
						{"Target", 1, "Limit0109", 1, {0, -0.0125}, 1}
					};
				};
			};
			class TargetLocked
			{
				condition = "TargetHeight>=1";
				class TargetSquare
				{
					type = "line";
					width = 4;
					points[] =
					{
						{"Target", 1, "Limit0109", 1, {0, -0.0508621}, 1},
						{"Target", 1, "Limit0109", 1, {0.050000001, 0}, 1},
						{"Target", 1, "Limit0109", 1, {0, 0.0508621}, 1},
						{"Target", 1, "Limit0109", 1, {-0.050000001, 0}, 1},
						{"Target", 1, "Limit0109", 1, {0, -0.0508621}, 1}
					};
				};
				class TargetSpeed0
				{
					type = "text";
					source = "static";
					text = "0";
					align = "left";
					scale = 1;
					pos[] = {{0.31, "0.09+0.15"}, 1};
					right[] = {{0.34999999, "0.09+0.15"}, 1};
					down[] = {{0.31, 0.285}, 1};
				};
				class TargetSpeed: SpeedNumber0
				{
					source = "LarTargetSpeed";
					sourcescale = 0.36000001;
					pos[] = {{0.28999999, "0.09+0.15"}, 1};
					right[] = {{0.33000001, "0.09+0.15"}, 1};
					down[] = {{0.28999999, 0.285}, 1};
				};
				class TargetHeight0
				{
					type = "text";
					source = "static";
					text = "0";
					align = "left";
					scale = 1;
					pos[] = {{0.81999999, "0.09+0.15"}, 1};
					right[] = {{0.86000001, "0.09+0.15"}, 1};
					down[] = {{0.81999999, 0.285}, 1};
				};
				class TargetHeight: AltitudeNumber0
				{
					source = "TargetHeight";
					sourcescale = 0.1;
					sourcelength = 1;
					pos[] = {{0.80000001, "0.09+0.15"}, 1};
					right[] = {{0.83999997, "0.09+0.15"}, 1};
					down[] = {{0.80000001, 0.285}, 1};
				};
			};
			class LAR
			{
				type = "group";
				condition = "bomb+mgun+atmissile+aamissile+rocket";
				class Lines
				{
					type = "line";
					width = 3;
					points[] =
					{
						{{0.23999999, 0.375}, 1},
						{{0.25999999, 0.375}, 1},
						{{0.25999999, 0.69499999}, 1},
						{{0.23999999, 0.69499999}, 1},
						{},
						{{0.23999999, 0.63099998}, 1},
						{{0.25999999, 0.63099998}, 1},
						{},
						{{0.23999999, 0.56699997}, 1},
						{{0.25999999, 0.56699997}, 1},
						{},
						{{0.23999999, 0.50300002}, 1},
						{{0.25999999, 0.50300002}, 1},
						{},
						{{0.23999999, 0.43900001}, 1},
						{{0.25999999, 0.43900001}, 1},
						{},
						{"LarTargetDist", -0.31999999, {0.27200001, 0.70700002}, 1},
						{"LarTargetDist", -0.31999999, {0.25999999, 0.69499999}, 1},
						{"LarTargetDist", -0.31999999, {0.27200001, 0.68300003}, 1},
						{"LarTargetDist", -0.31999999, {0.27200001, 0.69199997}, 1},
						{"LarTargetDist", -0.31999999, {0.28200001, 0.69199997}, 1},
						{"LarTargetDist", -0.31999999, {0.28200001, 0.69800001}, 1},
						{"LarTargetDist", -0.31999999, {0.27200001, 0.69800001}, 1},
						{"LarTargetDist", -0.31999999, {0.27200001, 0.70700002}, 1}
					};
				};
				class RadarSearch
				{
					condition = "activeSensorsOn - missilelocked - missilelocking";
					class Shape
					{
						type = "line";
						width = 3;
						points[] =
						{
							{{0.72500002, 0.375}, 1},
							{{0.74000001, 0.375}, 1},
							{{0.74000001, 0.69499999}, 1},
							{{0.72500002, 0.69499999}, 1},
							{},
							{{0.74000001, 0.53500003}, 1},
							{{0.72500002, 0.53500003}, 1},
							{},
							{{0.75999999, 0.51899999}, 1},
							{{0.75999999, 0.551}, 1},
							{},
							{{0.755, 0.52219999}, 1},
							{{0.74000001, 0.52219999}, 1},
							{},
							{{0.74000001, 0.5478}, 1},
							{{0.755, 0.5478}, 1},
							{},
							{{0.47, 0.71499997}, 1},
							{{0.52999997, 0.71499997}, 1}
						};
					};
					class RadarTopText
					{
						type = "text";
						source = "static";
						text = "60";
						scale = 1;
						sourcescale = 1;
						align = "center";
						pos[] = {{"0.96-0.26", 0.35624999}, 1};
						right[] = {{0.73500001, 0.35624999}, 1};
						down[] = {{"0.96-0.26", 0.39125001}, 1};
					};
					class RadarElevText
					{
						type = "text";
						source = "static";
						text = "0";
						scale = 1;
						sourcescale = 1;
						align = "center";
						pos[] = {{"1.035-0.26", 0.51899999}, 1};
						right[] = {{0.81, 0.51899999}, 1};
						down[] = {{"1.035-0.26", 0.55400002}, 1};
					};
				};
				class Poly
				{
					type = "polygon";
					points[] =
					{
						{{"LarAmmoMin", -0.31999999, {0.26100001, 0.69499999}, 1}, {"LarAmmoMin", -0.31999999, {0.26100001, 0.69999999}, 1}, {"LarAmmoMin", -0.31999999, {0.27200001, 0.69999999}, 1}, {"LarAmmoMin", -0.31999999, {0.27200001, 0.69499999}, 1}},
						{{"LarAmmoMin", -0.31999999, {0.26100001, 0.62}, 1}, {"LarAmmoMin", -0.31999999, {0.26100001, 0.63}, 1}, {"LarAmmoMin", -0.31999999, {0.27200001, 0.63}, 1}, {"LarAmmoMin", -0.31999999, {0.27200001, 0.62}, 1}},
						{{"LarAmmoMax", -0.31999999, {0.26100001, 0.78500003}, 1}, {"LarAmmoMax", -0.31999999, {0.26100001, 0.79000002}, 1}, {"LarAmmoMax", -0.31999999, {0.27200001, 0.79000002}, 1}, {"LarAmmoMax", -0.31999999, {0.27200001, 0.78500003}, 1}}
					};
				};
				class LARText1
				{
					type = "text";
					source = "LarTop";
					sourcescale = "0.001*1.5";
					scale = 1;
					pos[] = {{0.235, 0.361}, 1};
					right[] = {{0.27000001, 0.361}, 1};
					down[] = {{0.235, 0.389}, 1};
					align = "left";
				};
				class LARText2: LARText1
				{
					source = "LarTop";
					sourceprecision = -1;
					sourcescale = "0.0008*1.5";
					pos[] = {{0.235, 0.42500001}, 1};
					right[] = {{0.27000001, 0.42500001}, 1};
					down[] = {{0.235, 0.45300001}, 1};
				};
				class LARText3: LARText1
				{
					source = "LarTop";
					sourceprecision = -1;
					sourcescale = "0.0006*1.5";
					pos[] = {{0.235, 0.48899999}, 1};
					right[] = {{0.27000001, 0.48899999}, 1};
					down[] = {{0.235, 0.51700002}, 1};
				};
				class LARText4: LARText1
				{
					source = "LarTop";
					sourceprecision = -1;
					sourcescale = "0.0004*1.5";
					pos[] = {{0.235, 0.55299997}, 1};
					right[] = {{0.27000001, 0.55299997}, 1};
					down[] = {{0.235, 0.58099997}, 1};
				};
				class LARText5: LARText1
				{
					source = "LarTop";
					sourceprecision = -1;
					sourcescale = "0.0002*1.5";
					pos[] = {{0.235, 0.61699998}, 1};
					right[] = {{0.27000001, 0.61699998}, 1};
					down[] = {{0.235, 0.64499998}, 1};
				};
				class LARText6: LARText1
				{
					source = "static";
					text = "0";
					sourceprecision = -1;
					sourcescale = "0.0002*1.5";
					pos[] = {{0.235, 0.68099999}, 1};
					right[] = {{0.27000001, 0.68099999}, 1};
					down[] = {{0.235, 0.70899999}, 1};
				};
			};
			class RadarBoxes
			{
				type = "radar";
				pos0[] = {0.5, 0.52999997};
				pos10[] = {1.08, 1.12};
				width = 4;
				points[] =
				{
					{{0, -0.040689699}, 1},
					{{0.0069439998, -0.040071201}, 1},
					{{0.01368, -0.0382361}, 1},
					{{0.02, -0.035237201}, 1},
					{{0.025712, -0.031168301}, 1},
					{{0.03064, -0.0261553}, 1},
					{{0.034639999, -0.020344799}, 1},
					{{0.037588, -0.0139159}, 1},
					{{0.039391998, -0.0070637199}, 1},
					{{0.039999999, 0}, 1},
					{{0.039391998, 0.0070637199}, 1},
					{{0.037588, 0.0139159}, 1},
					{{0.034639999, 0.020344799}, 1},
					{{0.03064, 0.0261553}, 1},
					{{0.025712, 0.031168301}, 1},
					{{0.02, 0.035237201}, 1},
					{{0.01368, 0.0382361}, 1},
					{{0.0069439998, 0.040071201}, 1},
					{{0, 0.040689699}, 1},
					{{-0.0069439998, 0.040071201}, 1},
					{{-0.01368, 0.0382361}, 1},
					{{-0.02, 0.035237201}, 1},
					{{-0.025712, 0.031168301}, 1},
					{{-0.03064, 0.0261553}, 1},
					{{-0.034639999, 0.020344799}, 1},
					{{-0.037588, 0.0139159}, 1},
					{{-0.039391998, 0.0070637199}, 1},
					{{-0.039999999, 0}, 1},
					{{-0.039391998, -0.0070637199}, 1},
					{{-0.037588, -0.0139159}, 1},
					{{-0.034639999, -0.020344799}, 1},
					{{-0.03064, -0.0261553}, 1},
					{{-0.025712, -0.031168301}, 1},
					{{-0.02, -0.035237201}, 1},
					{{-0.01368, -0.0382361}, 1},
					{{-0.0069439998, -0.040071201}, 1},
					{{0, -0.040689699}, 1},
					{}
				};
			};
		};
	};
	class Stores
	{
		topLeft = "mfd1 lh";
		topRight = "mfd1 ph";
		bottomLeft = "mfd1 ld";
		borderLeft = 0;
		borderRight = 0;
		borderTop = 0;
		borderBottom = 0;
		enableParallax = 0;
		font = "rhs_digital_font_rus";
		turret[] = {-1};
		color[] = {0.15, 1, 0.15, 1};
		class Bones
		{
		};
		class Draw
		{
			alpha = 0.8;
			color[] = {0.15, 1, 0.15};
			condition = "on";
			class Title
			{
				type = "text";
				source = "static";
				align = "center";
				scale = 1;
				sourceScale = 1;
				text = "ПОДВЕСКИ";
				pos[] = {{0.5, 0.06}, 1};
				right[] = {{0.58, 0.06}, 1};
				down[] = {{0.5, 0.14}, 1};
			};
			class Cells
			{
				type = "line";
				width = 2;
				points[] =
				{
					{{0.0615, 0.276}, 1},
					{{0.1135, 0.276}, 1},
					{{0.1135, 0.364}, 1},
					{{0.0615, 0.364}, 1},
					{{0.0615, 0.276}, 1},
					{},
					{{0.0615, 0.496}, 1},
					{{0.1135, 0.496}, 1},
					{{0.1135, 0.584}, 1},
					{{0.0615, 0.584}, 1},
					{{0.0615, 0.496}, 1},
					{},
					{{0.1365, 0.276}, 1},
					{{0.1885, 0.276}, 1},
					{{0.1885, 0.364}, 1},
					{{0.1365, 0.364}, 1},
					{{0.1365, 0.276}, 1},
					{},
					{{0.1365, 0.496}, 1},
					{{0.1885, 0.496}, 1},
					{{0.1885, 0.584}, 1},
					{{0.1365, 0.584}, 1},
					{{0.1365, 0.496}, 1},
					{},
					{{0.2115, 0.276}, 1},
					{{0.2635, 0.276}, 1},
					{{0.2635, 0.364}, 1},
					{{0.2115, 0.364}, 1},
					{{0.2115, 0.276}, 1},
					{},
					{{0.2115, 0.496}, 1},
					{{0.2635, 0.496}, 1},
					{{0.2635, 0.584}, 1},
					{{0.2115, 0.584}, 1},
					{{0.2115, 0.496}, 1},
					{},
					{{0.2865, 0.276}, 1},
					{{0.3385, 0.276}, 1},
					{{0.3385, 0.364}, 1},
					{{0.2865, 0.364}, 1},
					{{0.2865, 0.276}, 1},
					{},
					{{0.2865, 0.496}, 1},
					{{0.3385, 0.496}, 1},
					{{0.3385, 0.584}, 1},
					{{0.2865, 0.584}, 1},
					{{0.2865, 0.496}, 1},
					{},
					{{0.3615, 0.276}, 1},
					{{0.4135, 0.276}, 1},
					{{0.4135, 0.364}, 1},
					{{0.3615, 0.364}, 1},
					{{0.3615, 0.276}, 1},
					{},
					{{0.3615, 0.496}, 1},
					{{0.4135, 0.496}, 1},
					{{0.4135, 0.584}, 1},
					{{0.3615, 0.584}, 1},
					{{0.3615, 0.496}, 1},
					{},
					{{0.4365, 0.276}, 1},
					{{0.4885, 0.276}, 1},
					{{0.4885, 0.364}, 1},
					{{0.4365, 0.364}, 1},
					{{0.4365, 0.276}, 1},
					{},
					{{0.4365, 0.496}, 1},
					{{0.4885, 0.496}, 1},
					{{0.4885, 0.584}, 1},
					{{0.4365, 0.584}, 1},
					{{0.4365, 0.496}, 1},
					{},
					{{0.5115, 0.276}, 1},
					{{0.5635, 0.276}, 1},
					{{0.5635, 0.364}, 1},
					{{0.5115, 0.364}, 1},
					{{0.5115, 0.276}, 1},
					{},
					{{0.5115, 0.496}, 1},
					{{0.5635, 0.496}, 1},
					{{0.5635, 0.584}, 1},
					{{0.5115, 0.584}, 1},
					{{0.5115, 0.496}, 1},
					{},
					{{0.5865, 0.276}, 1},
					{{0.6385, 0.276}, 1},
					{{0.6385, 0.364}, 1},
					{{0.5865, 0.364}, 1},
					{{0.5865, 0.276}, 1},
					{},
					{{0.5865, 0.496}, 1},
					{{0.6385, 0.496}, 1},
					{{0.6385, 0.584}, 1},
					{{0.5865, 0.584}, 1},
					{{0.5865, 0.496}, 1},
					{},
					{{0.6615, 0.276}, 1},
					{{0.7135, 0.276}, 1},
					{{0.7135, 0.364}, 1},
					{{0.6615, 0.364}, 1},
					{{0.6615, 0.276}, 1},
					{},
					{{0.6615, 0.496}, 1},
					{{0.7135, 0.496}, 1},
					{{0.7135, 0.584}, 1},
					{{0.6615, 0.584}, 1},
					{{0.6615, 0.496}, 1},
					{},
					{{0.7365, 0.276}, 1},
					{{0.7885, 0.276}, 1},
					{{0.7885, 0.364}, 1},
					{{0.7365, 0.364}, 1},
					{{0.7365, 0.276}, 1},
					{},
					{{0.7365, 0.496}, 1},
					{{0.7885, 0.496}, 1},
					{{0.7885, 0.584}, 1},
					{{0.7365, 0.584}, 1},
					{{0.7365, 0.496}, 1},
					{},
					{{0.8115, 0.276}, 1},
					{{0.8635, 0.276}, 1},
					{{0.8635, 0.364}, 1},
					{{0.8115, 0.364}, 1},
					{{0.8115, 0.276}, 1},
					{},
					{{0.8115, 0.496}, 1},
					{{0.8635, 0.496}, 1},
					{{0.8635, 0.584}, 1},
					{{0.8115, 0.584}, 1},
					{{0.8115, 0.496}, 1},
					{},
					{{0.8865, 0.276}, 1},
					{{0.9385, 0.276}, 1},
					{{0.9385, 0.364}, 1},
					{{0.8865, 0.364}, 1},
					{{0.8865, 0.276}, 1},
					{},
					{{0.8865, 0.496}, 1},
					{{0.9385, 0.496}, 1},
					{{0.9385, 0.584}, 1},
					{{0.8865, 0.584}, 1},
					{{0.8865, 0.496}, 1}
				};
			};
			class Pylon1
			{
				type = "pylonicon";
				name = "rhs_su25_box";
				pos[] = {{0.0875, 0.32}, 1};
				pylon = 1;
			};
			class Pylon3
			{
				type = "pylonicon";
				name = "rhs_su25_box";
				pos[] = {{0.1625, 0.32}, 1};
				pylon = 3;
			};
			class Pylon5
			{
				type = "pylonicon";
				name = "rhs_su25_box";
				pos[] = {{0.2375, 0.32}, 1};
				pylon = 5;
			};
			class Pylon7
			{
				type = "pylonicon";
				name = "rhs_su25_box";
				pos[] = {{0.3125, 0.32}, 1};
				pylon = 7;
			};
			class Pylon9
			{
				type = "pylonicon";
				name = "rhs_su25_box";
				pos[] = {{0.3875, 0.32}, 1};
				pylon = 9;
			};
			class Pylon11
			{
				type = "pylonicon";
				name = "rhs_su25_box";
				pos[] = {{0.4625, 0.32}, 1};
				pylon = 11;
			};
			class Pylon12
			{
				type = "pylonicon";
				name = "rhs_su25_box";
				pos[] = {{0.5375, 0.32}, 1};
				pylon = 12;
			};
			class Pylon10
			{
				type = "pylonicon";
				name = "rhs_su25_box";
				pos[] = {{0.6125, 0.32}, 1};
				pylon = 10;
			};
			class Pylon8
			{
				type = "pylonicon";
				name = "rhs_su25_box";
				pos[] = {{0.6875, 0.32}, 1};
				pylon = 8;
			};
			class Pylon6
			{
				type = "pylonicon";
				name = "rhs_su25_box";
				pos[] = {{0.7625, 0.32}, 1};
				pylon = 6;
			};
			class Pylon4
			{
				type = "pylonicon";
				name = "rhs_su25_box";
				pos[] = {{0.8375, 0.32}, 1};
				pylon = 4;
			};
			class Pylon2
			{
				type = "pylonicon";
				name = "rhs_su25_box";
				pos[] = {{0.9125, 0.32}, 1};
				pylon = 2;
			};
			class Number1
			{
				type = "text";
				source = "static";
				align = "center";
				scale = 1;
				sourceScale = 1;
				text = "1";
				pos[] = {{0.0875, 0.39}, 1};
				right[] = {{0.137, 0.39}, 1};
				down[] = {{0.0875, 0.445}, 1};
			};
			class Number3
			{
				type = "text";
				source = "static";
				align = "center";
				scale = 1;
				sourceScale = 1;
				text = "3";
				pos[] = {{0.1625, 0.39}, 1};
				right[] = {{0.212, 0.39}, 1};
				down[] = {{0.1625, 0.445}, 1};
			};
			class Number5
			{
				type = "text";
				source = "static";
				align = "center";
				scale = 1;
				sourceScale = 1;
				text = "5";
				pos[] = {{0.2375, 0.39}, 1};
				right[] = {{0.287, 0.39}, 1};
				down[] = {{0.2375, 0.445}, 1};
			};
			class Number7
			{
				type = "text";
				source = "static";
				align = "center";
				scale = 1;
				sourceScale = 1;
				text = "7";
				pos[] = {{0.3125, 0.39}, 1};
				right[] = {{0.362, 0.39}, 1};
				down[] = {{0.3125, 0.445}, 1};
			};
			class Number9
			{
				type = "text";
				source = "static";
				align = "center";
				scale = 1;
				sourceScale = 1;
				text = "9";
				pos[] = {{0.3875, 0.39}, 1};
				right[] = {{0.437, 0.39}, 1};
				down[] = {{0.3875, 0.445}, 1};
			};
			class Number11
			{
				type = "text";
				source = "static";
				align = "center";
				scale = 1;
				sourceScale = 1;
				text = "11";
				pos[] = {{0.4625, 0.39}, 1};
				right[] = {{0.512, 0.39}, 1};
				down[] = {{0.4625, 0.445}, 1};
			};
			class Number12
			{
				type = "text";
				source = "static";
				align = "center";
				scale = 1;
				sourceScale = 1;
				text = "12";
				pos[] = {{0.5375, 0.39}, 1};
				right[] = {{0.587, 0.39}, 1};
				down[] = {{0.5375, 0.445}, 1};
			};
			class Number10
			{
				type = "text";
				source = "static";
				align = "center";
				scale = 1;
				sourceScale = 1;
				text = "10";
				pos[] = {{0.6125, 0.39}, 1};
				right[] = {{0.662, 0.39}, 1};
				down[] = {{0.6125, 0.445}, 1};
			};
			class Number8
			{
				type = "text";
				source = "static";
				align = "center";
				scale = 1;
				sourceScale = 1;
				text = "8";
				pos[] = {{0.6875, 0.39}, 1};
				right[] = {{0.737, 0.39}, 1};
				down[] = {{0.6875, 0.445}, 1};
			};
			class Number6
			{
				type = "text";
				source = "static";
				align = "center";
				scale = 1;
				sourceScale = 1;
				text = "6";
				pos[] = {{0.7625, 0.39}, 1};
				right[] = {{0.812, 0.39}, 1};
				down[] = {{0.7625, 0.445}, 1};
			};
			class Number4
			{
				type = "text";
				source = "static";
				align = "center";
				scale = 1;
				sourceScale = 1;
				text = "4";
				pos[] = {{0.8375, 0.39}, 1};
				right[] = {{0.887, 0.39}, 1};
				down[] = {{0.8375, 0.445}, 1};
			};
			class Number2
			{
				type = "text";
				source = "static";
				align = "center";
				scale = 1;
				sourceScale = 1;
				text = "2";
				pos[] = {{0.9125, 0.39}, 1};
				right[] = {{0.962, 0.39}, 1};
				down[] = {{0.9125, 0.445}, 1};
			};
			class Name1
			{
				type = "pylonicon";
				name = "rhs_rus_ammoname";
				pos[] = {{0.5, 0.68}, 1};
				pylon = 1;
			};
			class Name3: Name1
			{
				pylon = 3;
			};
			class Name5: Name1
			{
				pylon = 5;
			};
			class Name7: Name1
			{
				pylon = 7;
			};
			class Name9: Name1
			{
				pylon = 9;
			};
			class Name11: Name1
			{
				pylon = 11;
			};
			class Name12: Name1
			{
				pylon = 12;
			};
			class Name10: Name1
			{
				pylon = 10;
			};
			class Name8: Name1
			{
				pylon = 8;
			};
			class Name6: Name1
			{
				pylon = 6;
			};
			class Name4: Name1
			{
				pylon = 4;
			};
			class Name2: Name1
			{
				pylon = 2;
			};
			class Gun
			{
				type = "group";
				condition = "mgun";
				class Text
				{
					type = "text";
					source = "static";
					align = "center";
					scale = 1;
					sourceScale = 1;
					text = "ГШ";
					pos[] = {{0.5, 0.7}, 1};
					right[] = {{0.57, 0.7}, 1};
					down[] = {{0.5, 0.77}, 1};
				};
			};
			class AmmoText
			{
				type = "text";
				source = "static";
				align = "right";
				scale = 1;
				sourceScale = 1;
				text = "БК";
				pos[] = {{0.08, 0.86}, 1};
				right[] = {{0.15, 0.86}, 1};
				down[] = {{0.08, 0.93}, 1};
			};
			class Ammo
			{
				type = "text";
				source = "ammo";
				align = "right";
				scale = 1;
				sourceScale = 1;
				pos[] = {{0.24, 0.86}, 1};
				right[] = {{0.31, 0.86}, 1};
				down[] = {{0.24, 0.93}, 1};
			};
			class CMText
			{
				type = "text";
				source = "static";
				align = "right";
				scale = 1;
				sourceScale = 1;
				text = "ЛТЦ";
				pos[] = {{0.55, 0.86}, 1};
				right[] = {{0.62, 0.86}, 1};
				down[] = {{0.55, 0.93}, 1};
			};
			class CM
			{
				type = "text";
				source = "cmammo";
				align = "right";
				scale = 1;
				sourceScale = 1;
				pos[] = {{0.76, 0.86}, 1};
				right[] = {{0.83, 0.86}, 1};
				down[] = {{0.76, 0.93}, 1};
			};
		};
	};
	class Systems
	{
		topLeft = "fmc lh";
		topRight = "fmc ph";
		bottomLeft = "fmc ld";
		borderLeft = 0;
		borderRight = 0;
		borderTop = 0;
		borderBottom = 0;
		enableParallax = 0;
		font = "rhs_digital_font_rus";
		turret[] = {-1};
		color[] = {0.15, 1, 0.15, 1};
		class Bones
		{
		};
		class Draw
		{
			alpha = 0.8;
			color[] = {0.15, 1, 0.15};
			condition = "on";
			class FuelText
			{
				type = "text";
				source = "static";
				align = "right";
				scale = 1;
				sourceScale = 1;
				text = "ТОПЛ";
				pos[] = {{0.06, 0.08}, 1};
				right[] = {{0.192, 0.08}, 1};
				down[] = {{0.06, 0.2}, 1};
			};
			class Fuel
			{
				type = "text";
				source = "fuel";
				align = "left";
				scale = 1;
				sourceScale = 100;
				pos[] = {{0.94, 0.08}, 1};
				right[] = {{1.072, 0.08}, 1};
				down[] = {{0.94, 0.2}, 1};
			};
			class ThrottleText
			{
				type = "text";
				source = "static";
				align = "right";
				scale = 1;
				sourceScale = 1;
				text = "РУД";
				pos[] = {{0.06, 0.25}, 1};
				right[] = {{0.192, 0.25}, 1};
				down[] = {{0.06, 0.37}, 1};
			};
			class Throttle
			{
				type = "text";
				source = "throttle";
				align = "left";
				scale = 1;
				sourceScale = 100;
				pos[] = {{0.94, 0.25}, 1};
				right[] = {{1.072, 0.25}, 1};
				down[] = {{0.94, 0.37}, 1};
			};
			class HeadingText
			{
				type = "text";
				source = "static";
				align = "right";
				scale = 1;
				sourceScale = 1;
				text = "КУРС";
				pos[] = {{0.06, 0.42}, 1};
				right[] = {{0.192, 0.42}, 1};
				down[] = {{0.06, 0.54}, 1};
			};
			class Heading
			{
				type = "text";
				source = "heading";
				align = "left";
				scale = 1;
				sourceScale = 1;
				pos[] = {{0.94, 0.42}, 1};
				right[] = {{1.072, 0.42}, 1};
				down[] = {{0.94, 0.54}, 1};
			};
			class AltitudeText
			{
				type = "text";
				source = "static";
				align = "right";
				scale = 1;
				sourceScale = 1;
				text = "ВЫС";
				pos[] = {{0.06, 0.59}, 1};
				right[] = {{0.192, 0.59}, 1};
				down[] = {{0.06, 0.71}, 1};
			};
			class Altitude
			{
				type = "text";
				source = "altitudeASL";
				align = "left";
				scale = 1;
				sourceScale = 1;
				pos[] = {{0.94, 0.59}, 1};
				right[] = {{1.072, 0.59}, 1};
				down[] = {{0.94, 0.71}, 1};
			};
			class GText
			{
				type = "text";
				source = "static";
				align = "right";
				scale = 1;
				sourceScale = 1;
				text = "ПЕР";
				pos[] = {{0.06, 0.76}, 1};
				right[] = {{0.192, 0.76}, 1};
				down[] = {{0.06, 0.88}, 1};
			};
			class G
			{
				type = "text";
				source = "gmeter";
				align = "left";
				scale = 1;
				sourceScale = 1;
				sourceLength = 1;
				sourcePrecision = 1;
				pos[] = {{0.94, 0.76}, 1};
				right[] = {{1.072, 0.76}, 1};
				down[] = {{0.94, 0.88}, 1};
			};
		};
	};
};
