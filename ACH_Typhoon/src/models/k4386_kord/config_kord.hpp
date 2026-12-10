
	// --- KamAZ-4386 with a 12.7 mm Kord on an MCTAGS-style gunner protection (model: src/tools/kord_merge.js) ---
	// Built like the 2S41: BM-30-D base (turret, hitpoints, MFD), the unarmed body, model and seats.
	// Crew: driver + gunner (standing in the roof ring, vanilla Offroad M2 pose) + 7 seats like the unarmed K4386.
	class ACH_Typhoon_K4386_Kord_base: ACH_Typhoon_K4386_BM30D_base
	{
		_generalMacro="ACH_Typhoon_K4386_Kord_base";
		displayName="КамАЗ-4386 (Корд)";
		model="\ACH_Typhoon\ACH_Typhoon_K4386_Kord.p3d";
		editorPreview="\ACH_Typhoon\ui\ACH_Typhoon_KamAZ4386_unarmed_preview_ca.paa";
		Icon="\ACH_Typhoon\ui\ACH_Typhoon_KamAZ4386_unarmed_mapicon_ca.paa";
		picture="\ACH_Typhoon\ui\ACH_Typhoon_KamAZ4386_unarmed_icon_ca.paa";
		class Library
		{
			libTextDesc="KamAZ-4386 Typhoon-VDV with a 12.7 mm Kord heavy machine gun in an open roof mount with all-round armour plates and armoured glass.";
		};
		threat[]={0.80000001,0.40000001,0.30000001};
		cargoaction[]=
		{
			"RHS_UAZ_Cargo01",
			"RHS_UAZ_Cargo01",
			"RHS_UAZ_Cargo01",
			"RHS_UAZ_Cargo01",
			"RHS_UAZ_Cargo01",
			"RHS_UAZ_Cargo01",
			"RHS_UAZ_Cargo01"
		};
		cargoIsCoDriver[]={1,0};
		transportSoldier=7;
		cargoProxyIndexes[]={1,2,3,4,5,6,7};
		getInProxyOrder[]={1,2,3,4,5,6,7,8,9};
		hiddenSelections[]=
		{
			"camo1",
			"camo2",
			"camo_kord"
		};
		hiddenSelectionsTextures[]=
		{
			"ACH_Typhoon\data\ACH_Typhoon_K4386_body_dirt_co.paa",
			"ACH_Typhoon\data\ACH_Typhoon_K4386_turret_dirt_co.paa",
			"ACH_Typhoon\data\ach_typhoon_kord_dirt_co.paa"
		};
		class textureSources
		{
			class Green
			{
				displayName="Green";
				author="ACH";
				textures[]=
				{
					"ACH_Typhoon\data\ACH_Typhoon_K4386_body_co.paa",
					"ACH_Typhoon\data\ACH_Typhoon_K4386_turret_co.paa",
					"ACH_Typhoon\data\ach_typhoon_kord_co.paa"
				};
				factions[]={};
			};
			class Green_Dirt: Green
			{
				displayName="Green (Dirty)";
				textures[]=
				{
					"ACH_Typhoon\data\ACH_Typhoon_K4386_body_dirt_co.paa",
					"ACH_Typhoon\data\ACH_Typhoon_K4386_turret_dirt_co.paa",
					"ACH_Typhoon\data\ach_typhoon_kord_dirt_co.paa"
				};
			};
			class Tan: Green
			{
				displayName="Tan";
				textures[]=
				{
					"ACH_Typhoon\data\ACH_Typhoon_K4386_body_tan_co.paa",
					"ACH_Typhoon\data\ACH_Typhoon_K4386_turret_tan_co.paa",
					"ACH_Typhoon\data\ach_typhoon_kord_tan_co.paa"
				};
			};
			class Tan_Dirt: Green
			{
				displayName="Tan (Dirty)";
				textures[]=
				{
					"ACH_Typhoon\data\ACH_Typhoon_K4386_body_tan_dirt_co.paa",
					"ACH_Typhoon\data\ACH_Typhoon_K4386_turret_tan_dirt_co.paa",
					"ACH_Typhoon\data\ach_typhoon_kord_tan_dirt_co.paa"
				};
			};
		};
		textureList[]=
		{
			"Green_Dirt",1,
			"Green",1,
			"Tan_Dirt",0,
			"Tan",0
		};
		class Damage
		{
			tex[]={};
			mat[]=
			{
				"ACH_Typhoon\data\ACH_Typhoon_kamaz_glass.rvmat",
				"a3\data_f\glass_veh_armored_damage.rvmat",
				"a3\data_f\glass_veh_armored_damage.rvmat",
				"ACH_Typhoon\data\ACH_Typhoon_K4386_body.rvmat",
				"ACH_Typhoon\data\ACH_Typhoon_K4386_body_damage.rvmat",
				"ACH_Typhoon\data\ACH_Typhoon_K4386_body_destroy.rvmat",
				"ACH_Typhoon\data\ACH_Typhoon_K4386_turret.rvmat",
				"ACH_Typhoon\data\ACH_Typhoon_K4386_turret_damage.rvmat",
				"ACH_Typhoon\data\ACH_Typhoon_K4386_turret_destroy.rvmat",
				"ACH_Typhoon\data\ach_typhoon_kord.rvmat",
				"ACH_Typhoon\data\ach_typhoon_kord_damage.rvmat",
				"ACH_Typhoon\data\ach_typhoon_kord_destroy.rvmat",
				"a3\data_f\default.rvmat",
				"a3\data_f\default.rvmat",
				"a3\data_f\default_destruct.rvmat"
			};
		};
		class AnimationSources: AnimationSources
		{
			// muzzle flash of the Kord (model.cfg zasleh_rot / zasleh_hide)
			class muzzle_hide: recoil_source_2a42
			{
				weapon="rhs_weap_kord";
			};
			class muzzle_rot: recoil_source_2a42
			{
				source="ammorandom";
				weapon="rhs_weap_kord";
			};
		};
		class Turrets: Turrets
		{
			class MainTurret: MainTurret
			{
				gunnerName="Пулемётчик";
				weapons[]=
				{
					"rhs_weap_kord"
				};
				magazines[]=
				{
					"rhs_mag_127x108mm_150",
					"rhs_mag_127x108mm_150",
					"rhs_mag_127x108mm_150",
					"rhs_mag_127x108mm_150"
				};
				memoryPointGun="usti hlavne";
				gunBeg="usti hlavne";
				gunEnd="konec hlavne";
				selectionFireAnim="zasleh";
				// standing gunner in the open mount (vanilla Offroad M2 pose); hands follow the gun
				gunnerAction="gunner_offroad01";
				gunnerInAction="gunner_offroad01";
				gunnerLeftHandAnimName="otochlaven";
				gunnerRightHandAnimName="otochlaven";
				animationSourceStickX="";
				animationSourceStickY="";
				forceHideGunner=0;
				inGunnerMayFire=1;
				outGunnerMayFire=1;
				viewGunnerInExternal=1;
				castGunnerShadow=1;
				ejectDeadGunner=0;
				LODTurnedIn=-1;
				LODTurnedOut=-1;
				usePip=0;
				gunnerForceOptics=0;
				gunnerOutOpticsShowCursor=0;
				memoryPointGunnerOptics="gunnerview";
				gunnerOpticsModel="\A3\weapons_f\reticle\optics_empty";
				turretInfoType="RscOptics_Offroad_01";
				discreteDistance[]={100,200,300,400,500,600,800,1000,1200,1500,1700,2000};
				discreteDistanceInitIndex=2;
				minElev=-10;
				initElev=0;
				maxElev=45;
				maxhorizontalrotspeed=1.2;
				maxverticalrotspeed=1.2;
				stabilizedInAxes=0;
				disableSoundAttenuation=1;
				soundServo[]=
				{
					"A3\sounds_f\dummysound",
					9.9999997e-007,
					1
				};
				class ViewGunner
				{
					initAngleX=5;
					minAngleX=-65;
					maxAngleX=85;
					initAngleY=0;
					minAngleY=-150;
					maxAngleY=150;
					initFov=0.89999998;
					minFov=0.25;
					maxFov=1.25;
				};
				// one plain sight view (no BM-30-D thermal / AUTOTRACK modes)
				class OpticsIn
				{
					class Sight: ViewOptics
					{
						opticsDisplayName="";
						initAngleX=0;
						minAngleX=-30;
						maxAngleX=30;
						initAngleY=0;
						minAngleY=-100;
						maxAngleY=100;
						initFov=0.5;
						minFov=0.25;
						maxFov=0.75;
						visionMode[]=
						{
							"Normal"
						};
						gunnerOpticsModel="\A3\weapons_f\reticle\optics_empty";
					};
				};
			};
		};
	};
	class ACH_Typhoon_K4386_Kord: ACH_Typhoon_K4386_Kord_base
	{
		scope=2;
		scopeCurator=2;
		faction="rhs_faction_vdv";
		crew="rhs_vdv_driver_armored";
		typicalCargo[]=
		{
			"rhs_vdv_driver_armored"
		};
		editorSubcategory="rhs_EdSubcat_car";
	};
