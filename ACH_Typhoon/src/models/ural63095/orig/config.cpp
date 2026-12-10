class CfgPatches
{
	class ural63095
	{
		requiredAddons[] = {"A3_Soft_F_Beta"};
		requiredVersion = 0.1;
		units[] = {"mkk_ural63095_b","mkk_ural63095_r","mkk_ural63095_g"};
		weapons[] = {};
	};
};
class Turrets;
class CfgVehicles
{
	class Car;
	class Car_F: Car
	{
		class HitPoints;
	};
	class Truck_F: Car_F
	{
		class ViewPilot;
		class HitPoints: HitPoints
		{
			class HitHull;
			class HitEngine;
			class HitFuel;
			class HitLFWheel;
			class HitLMWheel;
			class HitLF2Wheel;
			class HitRFWheel;
			class HitRMWheel;
			class HitRF2Wheel;
		};
		class AnimationSources;
	};
	class ural63095_base: Truck_F
	{
		author = "lemfy";
		_generalMacro = "ural63095_base";
		displayName = "$STR_ural63095";
		model = "\ural63095\ural63095.p3d";
	//	editorSubcategory = "EdSubcat_Tanks";
	//	editorSubcategory = "EdSubcat_Cars";
		editorSubcategory = "rhs_EdSubcat_truck";
		editorPreview = "\ural63095\data\ui\ural_prew.jpg";
		picture = "\ural63095\data\ui\ural_side.paa";
		Icon = "\ural63095\data\ui\ural_top.paa";
		cost = 50000;
		supplyRadius = 5;
		memoryPointSupply = "supply";
		memoryPointTaskMarker = "TaskMarker_1_pos";
		slingLoadCargoMemoryPoints[] = {"SlingLoadCargo1","SlingLoadCargo2","SlingLoadCargo3","SlingLoadCargo4"};
		weapons[] = {"TruckHorn3"};
		magazines[] = {};
		damageResistance = 0.0024300001;
		accuracy = 0.3;
		steerAheadSimul = 0.5;
		steerAheadPlan = 0.38;
		transportAmmo = 0;
		transportRepair = 0;
		armor = 300;
		armorStructural = 15;
		class HitPoints: HitPoints
		{
			class HitHull: HitHull
			{
				armor = 0.25;
				material = -1;
				armorComponent="hit_hull";
				name="hit_hull_point";
				visual="-";
				passThrough = 1;
				minimalHit = 0.3;
				explosionShielding = 0.25;
				radius=0.18;
			};
			class HitEngine: HitEngine
			{
				armor = 0.25;
				material = -1;
				armorComponent = "hit_engine";
				name = "hit_engine_point";
				visual = "-";
				passThrough = 0.5;
				minimalHit = 0.3;
				explosionShielding = 0.2;
				radius = 0.18;
				class DestructionEffects
				{
					ammoExplosionEffect = "";
					class Engine_Smoke1
					{
						simulation = "particles";
						type = "SmallWreckSmoke";
						position = "engine_smoke";
						intensity = 0.5;
						interval = 1;
						lifeTime = 60;
					};
					class Engine_Fire: Engine_Smoke1
					{
						type = "SmallFireFPlace";
					};
					class Engine_Sounds: Engine_Smoke1
					{
						simulation = "sound";
						type = "Fire";
					};
					class Engine_Smoke_small1: Engine_Smoke1
					{
						type = "WeaponWreckSmoke";
						position = "engine_fire1";
					};
					class Engine_Smoke_small2: Engine_Smoke_small1
					{
						position = "engine_fire2";
					};
				};
			};
			class HitFuel: HitFuel
			{
				armor=0.4;
				material=-1;
				armorComponent="hit_fuel";
				name="hit_fuel_point";
				visual="-";
				passThrough=0.3;
				minimalHit=0.3;
				explosionShielding = 0.25;
				radius=0.11;
			};
			class HitLFWheel: HitLFWheel
			{
				radius = 0.3;
				visual = "wheel_1_1_hide";
				armorComponent = "wheel_1_1_hide";
				armor = -100;
				minimalHit = -0.1;
				explosionShielding = 0.6;
				passThrough = 0;
			};
			class HitLF2Wheel: HitLF2Wheel
			{
				radius = 0.3;
				visual = "wheel_1_2_hide";
				armorComponent = "wheel_1_2_hide";
				armor = -100;
				minimalHit = -0.1;
				explosionShielding = 0.6;
				passThrough = 0;
			};
			class HitLMWheel: HitLMWheel
			{
				radius = 0.3;
				visual = "wheel_1_3_hide";
				armorComponent = "wheel_1_3_hide";
				armor = -100;
				minimalHit = -0.1;
				explosionShielding = 0.6;
				passThrough = 0;
			};
			class HitRFWheel: HitRFWheel
			{
				radius = 0.3;
				visual = "wheel_2_1_hide";
				armorComponent = "wheel_2_1_hide";
				armor = -100;
				minimalHit = -0.1;
				explosionShielding = 0.6;
				passThrough = 0;
			};
			class HitRF2Wheel: HitRF2Wheel
			{
				radius = 0.3;
				visual = "wheel_2_2_hide";
				armorComponent = "wheel_2_2_hide";
				armor = -100;
				minimalHit = -0.1;
				explosionShielding = 0.6;
				passThrough = 0;
			};
			class HitRMWheel: HitRMWheel
			{
				radius = 0.3;
				visual = "wheel_2_3_damage";
				armorComponent = "wheel_2_3_hide";
				armor = -100;
				minimalHit = -0.1;
				explosionShielding = 0.6;
				passThrough = 0;
			};
			
			class HitGlass_door_l
			{
				armor = 1;
				material = -1;
				name = "glass_door_l";
				visual = "glass_door_l";
				passThrough = 0.2;
				explosionShielding = 3;
				radius = 0.15;
			};
			class HitGlass_door_r
			{
				armor = 1;
				material = -1;
				name = "glass_door_r";
				visual = "glass_door_r";
				passThrough = 0.2;
				explosionShielding = 3;
				radius = 0.15;
			};
			class HitGlass_ramp
			{
				armor = 1;
				material = -1;
				name = "glass_ramp";
				visual = "glass_ramp";
				passThrough = 0.2;
				explosionShielding = 3;
				radius = 0.1;
			};
			class HitGlass_front_l
			{
				armor = 1;
				material = -1;
				name = "glass_front_l";
				visual = "glass_front_l";
				passThrough = 0.2;
				explosionShielding = 3;
				radius = 0.15;
			};
			class HitGlass_front_r
			{
				armor = 1;
				material = -1;
				name = "glass_front_r";
				visual = "glass_front_r";
				passThrough = 0.2;
				explosionShielding = 3;
				radius = 0.15;
			};
			
			class HitGlass1
			{
				armor = 1;
				material = -1;
				name = "glass1";
				visual = "glass1";
				passThrough = 0.2;
				explosionShielding = 3;
				radius = 0.1;
			};
			class HitGlass2
			{
				armor = 1;
				material = -1;
				name = "glass2";
				visual = "glass2";
				passThrough = 0.2;
				explosionShielding = 3;
				radius = 0.1;
			};
			class HitGlass3
			{
				armor = 1;
				material = -1;
				name = "glass3";
				visual = "glass3";
				passThrough = 0.2;
				explosionShielding = 3;
				radius = 0.1;
			};
			class HitGlass4
			{
				armor = 1;
				material = -1;
				name = "glass4";
				visual = "glass4";
				passThrough = 0.2;
				explosionShielding = 3;
				radius = 0.1;
			};
		};
		wheelDamageThreshold = 0.1;
		wheelDamageRadiusCoef = 0.7;
		wheelDestroyRadiusCoef = 0.5;
		selectionBrakeLights = "brzdove svetlo";
		selectionBackLights = "zadni svetlo";
		driverDoor = "Door_LF";
		cargoDoors[] = {"Door_RF","Door_RF","door_back"};
		class AnimationSources: AnimationSources
		{
			class Door_LF
			{
				source = "door";
				animPeriod = 0.8;
				initPhase = 0;
				sound = "RHS_Ural_Door";
			};
			class Door_RF: Door_LF
			{
				source = "door";
				animPeriod = 0.8;
			};
			class door_back: Door_LF
			{
				source = "door";
				animPeriod = 2.5;
				sound = "";
				soundPosition = "ramp_axis";
			};
			class hatch
			{
				source = "door";
				initPhase = 0;
				animPeriod = 1;
				displayName = "";
				sound = "Van_02_Door_Front";
				soundposition = "Door1_sound";
			};
			class hit_glass_door_l
			{
				hitpoint = "HitGlass_door_l";
				source = "Hit";
			};
			class hit_glass_door_r
			{
				hitpoint = "HitGlass_door_r";
				source = "Hit";
			};
			class hit_glass_ramp
			{
				hitpoint = "HitGlass_ramp";
				source = "Hit";
			};
			class hit_glass_front_l
			{
				hitpoint = "HitGlass_front_l";
				source = "Hit";
			};
			class hit_glass_front_r
			{
				hitpoint = "HitGlass_front_r";
				source = "Hit";
			};
			class hit_glass1
			{
				hitpoint = "HitGlass1";
				source = "Hit";
			};
			class hit_glass2
			{
				hitpoint = "HitGlass2";
				source = "Hit";
			};
			class hit_glass3
			{
				hitpoint = "HitGlass3";
				source = "Hit";
			};
			class hit_glass4
			{
				hitpoint = "HitGlass4";
				source = "Hit";
			};
		};
		class UserActions
		{
			class door3_Open
			{
				displayName = "$STR_OpenHatch";
				displayNameDefault = "<img image='\A3\Ui_f\data\IGUI\Cfg\Actions\open_door_ca.paa' size='2.5' />";
				position = "";
				condition = "this doorPhase ""hatch"" < 0.5 and (player in crew this) and ((this getCargoIndex player)==0)";
				statement = "this animateDoor ['hatch', 1]";
				radius = 20;
				showWindow = 0;
				onlyForplayer = "false";
				shortcut = "";
			};
			class door3_Close: door3_Open
			{
				displayName = "$STR_CloseHatch";
				textToolTip = "Close hatch";
				condition = "this doorPhase ""hatch"" > 0.5 and (player in crew this) and ((this getCargoIndex player)==0)";
				statement = "this animateDoor ['hatch', 0]";
			};
		};
		class Exhausts
		{
			class Exhaust1
			{
				position = "exhaust";
				direction = "exhaust_dir";
				effect = "ExhaustEffectHTruck";
			};
		};
		initCargoAngleY = 185;
		simulation = "CarX";
		wheelCircumference = 3.51386;
		brakeIdleSpeed = 2.5;
		maxSpeed = 107;
		normalSpeedForwardCoef = 0.75;
		slowSpeedForwardCoef = 0.44999999;
		turnCoef = 2.8;
		terrainCoef = 1.5;
		dampersBumpCoef = 4.5;
		differentialType = "all_limited";
		frontRearSplit = 0.34999999;
		frontBias = 1.3;
		rearBias = 1.3;
		centreBias = 1.3;
		clutchStrength = 50;
		maxOmega = 251.327;
		minOmega = 83.775803;
		enginePower = 450;
		peakTorque = 3000;
		idleRPM = 800;
		redRPM = 2400;
		thrustDelay = 0.5;
		engineMOI = 7;
		dampingRateFullThrottle = 0.1;
		dampingRateZeroThrottleClutchEngaged = 3;
		dampingRateZeroThrottleClutchDisengaged = 0.1;
		torqueCurve[] = {{"(0/2300)","(0/2260)"},{"(1000/2300)","(1625/2260)"},{"(1400/2300)","(2100/2260)"},{"(1500/2300)","(2200/2260)"},{"(1550/2300)","(2260/2260)"},{"(1600/2300)","(2200/2260)"},{"(2300/2300)","(1700/2260)"},{"(4700/2300)","(0/2260)"}};
		changeGearMinEffectivity[] = {0.5,0.15,0.97,0.97,0.97,0.97,0.97,0.985};
		class complexGearbox
		{
			GearboxRatios[] = {"R1",-3,"N",0,"D1",3.43,"D2",2.01,"D3",1.42,"D4",1,"D5",0.83,"D6",0.59};
			TransmissionRatios[] = {"High",8};
			AmphibiousRatios[] = {"R1",-10,"N",0,"D1",20};
			gearBoxMode = "auto";
			moveOffGear = 1;
			driveString = "D";
			neutralString = "N";
			reverseString = "R";
		};
		switchTime = 0.5;
		latency = 1;
		accelAidForceCoef = 4;
		accelAidForceYOffset = -1.5;
		accelAidForceSpd = 2.5;
		antiRollbarForceCoef = 2;
		antiRollbarForceLimit = 2;
		antiRollbarSpeedMin = 15;
		antiRollbarSpeedMax = 65;
		class Wheels
		{
			class L1
			{
				side = "left";
				suspTravelDirection[] = {-0.125,-1,0};
				boneName = "wheel_1_1_damper";
				center = "wheel_1_1_axis";
				boundary = "wheel_1_1_bound";
				steering = 1;
				width = 0.35;
				mass = 187.5;
				Moi = 60;
				dampingRate = 1;
				dampingRateInAir = 4400;
				dampingRateDamaged = 10;
				dampingRateDestroyed = 1000;
				maxBrakeTorque = 45000;
				maxHandBrakeTorque = 0;
				suspForceAppPointOffset = "wheel_1_1_axis";
				tireForceAppPointOffset = "wheel_1_1_axis";
				maxCompression = 0.1125;
				maxDroop = 0.15;
				sprungMass = 2300;
				springStrength = 350000;
				springDamperRate = 35000;
				longitudinalStiffnessPerUnitGravity = 10000;
				latStiffX = 25;
				latStiffY = 180;
				frictionVsSlipGraph[] = {{0,1},{0.5,1},{1,1}};
			};
			class L2: L1
			{
				boneName = "wheel_1_2_damper";
				center = "wheel_1_2_axis";
				boundary = "wheel_1_2_bound";
				suspForceAppPointOffset = "wheel_1_2_axis";
				tireForceAppPointOffset = "wheel_1_2_axis";
				steering = 0;
				springStrength = 225000;
				springDamperRate = 32000;
				maxBrakeTorque = 16000;
				maxHandBrakeTorque = 16000;
				frictionVsSlipGraph[] = {{0,0.5},{0.1,1},{0.5,0.75}};
			};
			class L3: L2
			{
				boneName = "wheel_1_3_damper";
				center = "wheel_1_3_axis";
				boundary = "wheel_1_3_bound";
				suspForceAppPointOffset = "wheel_1_3_axis";
				tireForceAppPointOffset = "wheel_1_3_axis";
			};
			class R1: L1
			{
				side = "right";
				suspTravelDirection[] = {0.125,-1,0};
				boneName = "wheel_2_1_damper";
				center = "wheel_2_1_axis";
				boundary = "wheel_2_1_bound";
				suspForceAppPointOffset = "wheel_2_1_axis";
				tireForceAppPointOffset = "wheel_2_1_axis";
			};
			class R2: R1
			{
				boneName = "wheel_2_2_damper";
				center = "wheel_2_2_axis";
				boundary = "wheel_2_2_bound";
				suspForceAppPointOffset = "wheel_2_2_axis";
				tireForceAppPointOffset = "wheel_2_2_axis";
				steering = 0;
				springStrength = 225000;
				springDamperRate = 32000;
				maxBrakeTorque = 16000;
				maxHandBrakeTorque = 16000;
				frictionVsSlipGraph[] = {{0,0.5},{0.1,1},{0.5,0.75}};
			};
			class R3: R2
			{
				boneName = "wheel_2_3_damper";
				center = "wheel_2_3_axis";
				boundary = "wheel_2_3_bound";
				suspForceAppPointOffset = "wheel_2_3_axis";
				tireForceAppPointOffset = "wheel_2_3_axis";
			};
		};
		class RenderTargets
		{
			class mirror_Left
			{
				renderTarget = "rendertarget0";
				class CameraView1
				{
					pointPosition = "pip0_pos";
					pointDirection = "pip0_dir";
					renderVisionMode = 0;
					renderQuality = 2;
					fov = 0.7;
				};
			};
			class mirror_Right
			{
				renderTarget = "rendertarget1";
				class CameraView1
				{
					pointPosition = "pip1_pos";
					pointDirection = "pip1_dir";
					renderVisionMode = 0;
					renderQuality = 2;
					fov = 0.7;
				};
			};
		};
		extCameraPosition[] = {0.5,2.4,-12};
		camShakeCoef = 0.8;
		typicalCargo[] = {"B_Crew_F","B_Crew_F","B_Crew_F"};
		hasGunner = 0;
		driverRightHandAnimName = "";
		driverAction = "Truck_Driver";
		cargoAction[] = 
		{
			"passenger_apc_narrow_generic03",
			"passenger_generic01_leanright",
			"passenger_apc_generic01",
			"passenger_apc_generic01",
			"passenger_apc_generic03",
			"passenger_apc_narrow_generic01",
			"passenger_generic01_leanleft",
			"passenger_apc_generic03",
			"passenger_apc_narrow_generic02",
			"passenger_apc_generic02",
			"passenger_apc_generic01",
			"passenger_generic01_foldhands"
		};
		getInAction = "GetInMRAP_01";
		getOutAction = "GetOutLow";
		cargoIsCoDriver[] = {0,0,0};
		cargoGetInAction[] = {"GetInHemttBack","GetInHemttBack","GetInHemttBack"};
		cargoGetOutAction[] = {"GetOutHighZamak","GetOutHighZamak","GetOutHighZamak"};
		hideWeaponsDriver = 1;
		hideWeaponsCargo = 1;
		driverCompartments = "Compartment1";
		cargoCompartments[] = {"Compartment2","Compartment2","Compartment2","Compartment2","Compartment2","Compartment2"};
		showNVGCargo[] = {0,1};
		soundAttenuationCargo[] = {1,0};
		class Reflectors
		{
			class Left
			{
				color[] = {1000,1000,1000};
				ambient[] = {5,5,5};
				position = "Light_L";
				direction = "Light_L_end";
				hitpoint = "Light_L";
				selection = "Light_L";
				size = 2;
				innerAngle = 22;
				outerAngle = 35;
				coneFadeCoef = 1;
				intensity = 300;
				useFlare = 0;
				dayLight = 0;
				flareSize = 2.5;
				flareMaxDistance = 1500;
				class Attenuation
				{
					start = 0;
					constant = 0.5;
					linear = 0.1;
					quadratic = 1;
					hardLimitStart = 1000;
					hardLimitEnd = 1500;
				};
			};
			class Right: Left
			{
				position = "Light_R";
				direction = "Light_R_end";
				hitpoint = "Light_R";
				selection = "Light_R";
			};
		};
		aggregateReflectors[] = {"Left","Right"};
		class ViewPilot: ViewPilot
		{
			initAngleX = -15;
		};
		class CargoTurret;
		class Turrets: Turrets
		{
			class CargoTurret_1: CargoTurret
			{
				attenuationEffectType = "CarAttenuation";
				disableSoundAttenuation = 0;
				gunnerName = "$STR_Pass_Name_2";
				memoryPointsGetInGunner = "pos codriver";
				memoryPointsGetInGunnerDir = "pos codriver dir";
				proxyIndex = 2;
				gunnerAction = "passenger_apc_narrow_generic03still_ns";
				gunnerinAction = "passenger_apc_narrow_generic03still_ns";
				gunnerCompartments = "Compartment1";
				gunnerGetOutAction = "GetOutHelicopterCargo";
				gunnerGetInAction = "GetInMRAP_01";
				maxTurn = 85;
				minTurn = -85;
				minElev = -30;
				isPersonTurret = 0;
				LODTurnedIn = 1;
				LODTurnedOut = 1100;
				LODOpticsIn = 1100;
				hideWeaponsGunner = 1;
				gunnerDoor = "Door_RF";
			};
			class CargoTurret2: CargoTurret_1
			{
				attenuationEffectType = "CarAttenuation";
				disableSoundAttenuation = 0;
				gunnerName = "$STR_Pass_Name_2";
				memoryPointsGetInGunner = "pos codriver";
				memoryPointsGetInGunnerDir = "pos codriver dir";
				proxyIndex = 1;
				gunnerAction = "passenger_apc_narrow_generic03still_ns";
				gunnerinAction = "passenger_apc_narrow_generic03still_ns";
				gunnerCompartments = "Compartment1";
				gunnerGetOutAction = "GetOutHelicopterCargo";
				gunnerGetInAction = "GetInMRAP_01";
				maxTurn = 85;
				minTurn = -85;
				minElev = -30;
				isPersonTurret = 0;
				LODTurnedIn = 1;
				LODTurnedOut = 1100;
				LODOpticsIn = 1100;
				hideWeaponsGunner = 1;
				gunnerDoor = "Door_RF";
			};
		};
		castCargoShadow = 1;
		transportSoldier = 12;
		cargoProxyIndexes[] = {3,4,5,6,7,8,9,10,11,12,13,14};
		getInProxyOrder[] = {1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,16};
		class Damage
		{
			tex[] = {};
			mat[] = 
			{
				"ural63095\data\ext1.rvmat",
				"ural63095\data\ext1_damage.rvmat",
				"ural63095\data\ext1_destruct.rvmat",
				"ural63095\data\ext2.rvmat",
				"ural63095\data\ext2_damage.rvmat",
				"ural63095\data\ext2_destruct.rvmat",
				"ural63095\data\int.rvmat",
				"ural63095\data\int_damage.rvmat",
				"ural63095\data\int_destruct.rvmat",
				"ural63095\data\cabin.rvmat",
				"ural63095\data\cabin_damage.rvmat",
				"ural63095\data\cabin_destruct.rvmat",
				"ural63095\data\mg.rvmat",
				"ural63095\data\mg_damage.rvmat",
				"ural63095\data\mg_destruct.rvmat",
				"ural63095\data\reflectors.rvmat",
				"ural63095\data\reflectors_damage.rvmat",
				"ural63095\data\reflectors_destruct.rvmat",
				"ural63095\data\glass.rvmat",
				"A3\soft_f_beta\Truck_02\Data\Truck_02_glass_damage.rvmat",
				"A3\soft_f_beta\Truck_02\Data\Truck_02_glass_damage.rvmat"
			};
		};
		hiddenSelections[] = {"Camo1","Camo2","camo3"};
		hiddenSelectionsTextures[] = {"\ural63095\data\ext1_green1_co.paa","\ural63095\data\ext2_green1_co.paa","\ural63095\data\cabin_green1_co.paa"};
		class Library{};
		class TextureSources
		{
			class green
			{
				displayName = "$STR_ural_green";
				author = "lemfy";
				textures[] = {"\ural63095\data\ext1_green1_co.paa","\ural63095\data\ext2_green1_co.paa","\ural63095\data\cabin_green1_co.paa"};
			};
			class olive
			{
				displayName = "$STR_ural_olive";
				author = "lemfy";
				textures[] = {"\ural63095\data\ext1_olive_co.paa","\ural63095\data\ext2_olive_co.paa","\ural63095\data\cabin_olive_co.paa"};
			};
			class sand
			{
				displayName = "$STR_ural_sand";
				author = "lemfy";
				textures[] = {"\ural63095\data\ext1_sand_co.paa","\ural63095\data\ext2_sand_co.paa","\ural63095\data\cabin_sand_co.paa"};
			};
			class russian
			{
				displayName = "$STR_ural_russian";
				author = "lemfy";
				textures[] = {"\ural63095\data\ext1_russian_co.paa","\ural63095\data\ext2_russian_co.paa","\ural63095\data\cabin_russian_co.paa"};
			};
			class winter
			{
				displayName = "$STR_ural_winter";
				author = "lemfy";
				textures[] = {"\ural63095\data\ext1_winter_co.paa","\ural63095\data\ext2_winter_co.paa","\ural63095\data\cabin_winter_co.paa"};
			};
			class cdf
			{
				displayName = "$STR_ural_cdf";
				author = "lemfy";
				textures[] = {"\ural63095\data\ext1_cdf_co.paa","\ural63095\data\ext2_cdf_co.paa","\ural63095\data\cabin_cdf_co.paa"};
			};
			class chdkz
			{
				displayName = "$STR_ural_chdkz";
				author = "lemfy";
				textures[] = {"\ural63095\data\ext1_chdkz_co.paa","\ural63095\data\ext2_chdkz_co.paa","\ural63095\data\cabin_chdkz_co.paa"};
			};
			class field
			{
				displayName = "$STR_ural_field";
				author = "lemfy";
				textures[] = {"\ural63095\data\ext1_field_co.paa","\ural63095\data\ext2_field_co.paa","\ural63095\data\cabin_field_co.paa"};
			};
			class grey
			{
				displayName = "$STR_ural_grey";
				author = "lemfy";
				textures[] = {"\ural63095\data\ext1_grey_co.paa","\ural63095\data\ext2_grey_co.paa","\ural63095\data\cabin_grey_co.paa"};
			};
		};
		attenuationEffectType = "CarAttenuation";
		soundGetIn[] = {"A3\Sounds_F_EPB\Tracked\noises\get_in_out",0.56234133,1};
		soundGetOut[] = {"A3\Sounds_F_EPB\Tracked\noises\get_in_out",0.56234133,1,20};
		soundTurnIn[] = {"A3\Sounds_F\vehicles\noises\Turn_in_out",1.7782794,1,20};
		soundTurnOut[] = {"A3\Sounds_F\vehicles\noises\Turn_in_out",1.7782794,1,20};
		soundTurnInInternal[] = {"A3\Sounds_F\vehicles\noises\Turn_in_out",1.7782794,1,20};
		soundTurnOutInternal[] = {"A3\Sounds_F\vehicles\noises\Turn_in_out",1.7782794,1,20};
		soundDammage[] = {"",0.56234133,1};
		BushCrash1[] = {"A3\Sounds_F\vehicles2\armor\shared\collisions\Vehicle_Armor_Collision_Light_Bush_01",0.63095737,1,100};
		BushCrash2[] = {"A3\Sounds_F\vehicles2\armor\shared\collisions\Vehicle_Armor_Collision_Light_Bush_02",0.63095737,1,100};
		BushCrash3[] = {"A3\Sounds_F\vehicles2\armor\shared\collisions\Vehicle_Armor_Collision_Light_Bush_03",0.63095737,1,100};
		soundBushCrash[] = {"BushCrash1",0.33,"BushCrash2",0.33,"BushCrash3",0.33};
		buildCrash0[] = {"A3\Sounds_F\vehicles2\armor\shared\collisions\Vehicle_Armor_General_Collision_01",3.1622777,1,200};
		buildCrash1[] = {"A3\Sounds_F\vehicles2\armor\shared\collisions\Vehicle_Armor_General_Collision_02",3.1622777,1,200};
		buildCrash2[] = {"A3\Sounds_F\vehicles2\armor\shared\collisions\Vehicle_Armor_General_Collision_03",3.1622777,1,200};
		buildCrash3[] = {"A3\Sounds_F\vehicles2\armor\shared\collisions\Vehicle_Armor_General_Collision_04",3.1622777,1,200};
		buildCrash4[] = {"A3\Sounds_F\vehicles2\armor\shared\collisions\Vehicle_Armor_General_Collision_05",3.1622777,1,200};
		buildCrash5[] = {"A3\Sounds_F\vehicles2\armor\shared\collisions\Vehicle_Armor_General_Collision_06",3.1622777,1,200};
		soundBuildingCrash[] = {"buildCrash0",0.166,"buildCrash1",0.166,"buildCrash2",0.166,"buildCrash3",0.166,"buildCrash4",0.166,"buildCrash5",0.166};
		woodCrash0[] = {"A3\Sounds_F\vehicles2\armor\shared\collisions\Vehicle_Armor_General_Collision_01",3.1622777,1,200};
		woodCrash1[] = {"A3\Sounds_F\vehicles2\armor\shared\collisions\Vehicle_Armor_General_Collision_02",3.1622777,1,200};
		woodCrash2[] = {"A3\Sounds_F\vehicles2\armor\shared\collisions\Vehicle_Armor_General_Collision_03",3.1622777,1,200};
		woodCrash3[] = {"A3\Sounds_F\vehicles2\armor\shared\collisions\Vehicle_Armor_General_Collision_04",3.1622777,1,200};
		woodCrash4[] = {"A3\Sounds_F\vehicles2\armor\shared\collisions\Vehicle_Armor_General_Collision_05",3.1622777,1,200};
		woodCrash5[] = {"A3\Sounds_F\vehicles2\armor\shared\collisions\Vehicle_Armor_General_Collision_06",3.1622777,1,200};
		soundWoodCrash[] = {"woodCrash0",0.166,"woodCrash1",0.166,"woodCrash2",0.166,"woodCrash3",0.166,"woodCrash4",0.166,"woodCrash5",0.166};
		ArmorCrash0[] = {"A3\Sounds_F\vehicles2\armor\shared\collisions\Vehicle_Armor_General_Collision_01",3.1622777,1,200};
		ArmorCrash1[] = {"A3\Sounds_F\vehicles2\armor\shared\collisions\Vehicle_Armor_General_Collision_02",3.1622777,1,200};
		ArmorCrash2[] = {"A3\Sounds_F\vehicles2\armor\shared\collisions\Vehicle_Armor_General_Collision_03",3.1622777,1,200};
		ArmorCrash3[] = {"A3\Sounds_F\vehicles2\armor\shared\collisions\Vehicle_Armor_General_Collision_04",3.1622777,1,200};
		ArmorCrash4[] = {"A3\Sounds_F\vehicles2\armor\shared\collisions\Vehicle_Armor_General_Collision_05",3.1622777,1,200};
		ArmorCrash5[] = {"A3\Sounds_F\vehicles2\armor\shared\collisions\Vehicle_Armor_General_Collision_06",3.1622777,1,200};
		soundArmorCrash[] = {"ArmorCrash0",0.166,"ArmorCrash1",0.166,"ArmorCrash2",0.166,"ArmorCrash3",0.166,"ArmorCrash4",0.166,"ArmorCrash5",0.166};
		soundEngineOnInt[] = {"A3\Sounds_F\vehicles2\soft\Truck_02\Truck_02_Engine_Int_Start",0.501187,1};
		soundEngineOnExt[] = {"A3\Sounds_F\vehicles2\soft\Truck_02\Truck_02_Engine_Ext_Start",1.99526,1,50};
		soundEngineOffInt[] = {"A3\Sounds_F\vehicles2\soft\Truck_02\Truck_02_Engine_Int_stop",0.398107,1};
		soundEngineOffExt[] = {"A3\Sounds_F\vehicles2\soft\Truck_02\Truck_02_Engine_Ext_stop",1.99526,1,50};
		class sounds
		{
			soundSetsExt[] = {"Truck_02_Engine_RPM0_EXT_SoundSet","Truck_02_Engine_RPM1_EXT_SoundSet","Truck_02_Engine_RPM2_EXT_SoundSet","Truck_02_Engine_RPM3_EXT_SoundSet","Truck_02_Engine_RPM4_EXT_SoundSet","Truck_02_Rattling_EXT_SoundSet","Truck_02_Stress_EXT_SoundSet","Truck_02_Tires_Rock_Fast_EXT_SoundSet","Truck_02_Tires_Grass_Fast_EXT_SoundSet","Truck_02_Tires_Sand_Fast_EXT_SoundSet","Truck_02_Tires_Gravel_Fast_EXT_SoundSet","Truck_02_Tires_Mud_Fast_EXT_SoundSet","Truck_02_Tires_Asphalt_Fast_EXT_SoundSet","Truck_02_Tires_Water_Fast_EXT_SoundSet","Truck_02_Tires_Rock_Slow_EXT_SoundSet","Truck_02_Tires_Grass_Slow_EXT_SoundSet","Truck_02_Tires_Sand_Slow_EXT_SoundSet","Truck_02_Tires_Gravel_Slow_EXT_SoundSet","Truck_02_Tires_Mud_Slow_EXT_SoundSet","Truck_02_Tires_Asphalt_Slow_EXT_SoundSet","Truck_02_Tires_Water_Slow_EXT_SoundSet","Truck_02_Tires_Turn_Hard_EXT_SoundSet","Truck_02_Tires_Turn_Soft_EXT_SoundSet","Truck_02_Tires_Brake_Hard_EXT_SoundSet","Truck_02_Tires_Brake_Soft_EXT_SoundSet"};
			soundSetsInt[] = {"Truck_02_Engine_RPM0_INT_SoundSet","Truck_02_Engine_RPM1_INT_SoundSet","Truck_02_Engine_RPM2_INT_SoundSet","Truck_02_Engine_RPM3_INT_SoundSet","Truck_02_Engine_RPM4_INT_SoundSet","Truck_02_Rattling_INT_SoundSet","Truck_02_Stress_INT_SoundSet","Truck_02_Tires_Rock_Fast_INT_SoundSet","Truck_02_Tires_Grass_Fast_INT_SoundSet","Truck_02_Tires_Sand_Fast_INT_SoundSet","Truck_02_Tires_Gravel_Fast_INT_SoundSet","Truck_02_Tires_Mud_Fast_INT_SoundSet","Truck_02_Tires_Asphalt_Fast_INT_SoundSet","Truck_02_Tires_Water_Fast_INT_SoundSet","Truck_02_Tires_Rock_Slow_INT_SoundSet","Truck_02_Tires_Grass_Slow_INT_SoundSet","Truck_02_Tires_Sand_Slow_INT_SoundSet","Truck_02_Tires_Gravel_Slow_INT_SoundSet","Truck_02_Tires_Mud_Slow_INT_SoundSet","Truck_02_Tires_Asphalt_Slow_INT_SoundSet","Truck_02_Tires_Water_Slow_INT_SoundSet","Truck_02_Tires_Turn_Hard_INT_SoundSet","Truck_02_Tires_Turn_Soft_INT_SoundSet","Truck_02_Tires_Brake_Hard_INT_SoundSet","Truck_02_Tires_Brake_Soft_INT_SoundSet"};
		};
	};
	class mkk_ural63095_b: ural63095_base
	{
		side = 1;
		scope = 2;
		scopeCurator = 2;
		faction = "rhsgref_faction_cdf_ground_b";
		crew = "rhs_msv_crew";
		typicalCargo[] = {"rhs_msv_crew"};
		hiddenSelectionsTextures[] = {"\ural63095\data\ext1_cdf_co.paa","\ural63095\data\ext2_cdf_co.paa","\ural63095\data\cabin_cdf_co.paa"};
	};
	class mkk_ural63095_r: ural63095_base
	{
		side = 0;
		scope = 2;
		scopeCurator = 2;
		faction = "rhs_faction_vpvo";
		crew = "rhs_msv_crew";
		typicalCargo[] = {"rhs_msv_crew"};
	};
	class mkk_ural63095_g: ural63095_base
	{
		side = 2;
		scope = 2;
		scopeCurator = 2;
		faction = "rhsgref_faction_cdf_ground";
		crew = "rhs_msv_crew";
		typicalCargo[] = {"rhs_msv_crew"};
		hiddenSelectionsTextures[] = {"\ural63095\data\ext1_chdkz_co.paa","\ural63095\data\ext2_chdkz_co.paa","\ural63095\data\cabin_chdkz_co.paa"};
	};
};

class CfgMovesBasic
{
	class DefaultDie;
	class ManActions
	{
		Driver = "Driver";
	};
};

class CfgMovesMaleSdr: CfgMovesBasic
{
	class States
	{
		class Crew;
		class Driver: Crew
		{
			file = "\ural63095\data\anim\driver.rtm";
			interpolateTo[] = {"Driver",1};
		};
	};
};