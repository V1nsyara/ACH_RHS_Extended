// ACH_Su34: ИЛС и экраны, собран su34/src/tools/stage3_hud.js. Руками не править.

class MFD
{
	class AirplaneHUD
	{
		topLeft = "hud lh";
		topRight = "hud ph";
		bottomLeft = "hud ld";
		borderLeft = 0;
		borderRight = 0;
		borderTop = 0;
		borderBottom = 0;
		enableParallax = 1;
		font = "rhs_digital_font_rus";
		color[] = {0.15, 1, 0.15, 0.1};
		class Bones
		{
			class Boresight
			{
				type = "fixed";
				pos[] = {0.5, 0.081};
			};
			class Limit
			{
				type = "limit";
				limits[] = {0.1, 0.06, 0.9, 0.86};
			};
			class Velocity
			{
				type = "vector";
				source = "velocity";
				pos0[] = {0.5, 0.081};
				pos10[] = {1.47, 0.858};
			};
			class Target
			{
				type = "vector";
				source = "target";
				pos0[] = {0.5, 0.081};
				pos10[] = {1.47, 0.858};
			};
			class ImpactPoint
			{
				type = "vector";
				source = "ImpactPoint";
				pos0[] = {0.5, 0.081};
				pos10[] = {1.47, 0.858};
			};
			class ImpactPointRelative
			{
				type = "vector";
				source = "impactpointweaponRelative";
				pos0[] = {0.5, 0.081};
				pos10[] = {1.47, 0.858};
			};
			class WPPoint
			{
				type = "vector";
				source = "WPPoint";
				pos0[] = {0.5, 0.081};
				pos10[] = {1.47, 0.858};
			};
			class PilotCamera
			{
				type = "vector";
				source = "pilotcamera";
				pos0[] = {0.5, 0.081};
				pos10[] = {1.47, 0.858};
			};
			class Airport1
			{
				type = "vector";
				source = "airportCorner1";
				pos0[] = {0.5, 0.081};
				pos10[] = {1.47, 0.858};
			};
			class Airport2
			{
				type = "vector";
				source = "airportCorner2";
				pos0[] = {0.5, 0.081};
				pos10[] = {1.47, 0.858};
			};
			class Airport3
			{
				type = "vector";
				source = "airportCorner3";
				pos0[] = {0.5, 0.081};
				pos10[] = {1.47, 0.858};
			};
			class Airport4
			{
				type = "vector";
				source = "airportCorner4";
				pos0[] = {0.5, 0.081};
				pos10[] = {1.47, 0.858};
			};
			class ILS_H
			{
				type = "ils";
				pos0[] = {0.5, 0.081};
				pos3[] = {0.791, 0.081};
			};
			class ILS_W: ILS_H
			{
				pos3[] = {0.5, 0.3141};
			};
			class Level0
			{
				type = "horizon";
				pos0[] = {0.5, 0.081};
				pos10[] = {1.47, 0.858};
				angle = 0;
			};
			class LevelP5: Level0
			{
				angle = 5;
			};
			class LevelM5: Level0
			{
				angle = -5;
			};
			class LevelP10: Level0
			{
				angle = 10;
			};
			class LevelM10: Level0
			{
				angle = -10;
			};
			class LevelP15: Level0
			{
				angle = 15;
			};
			class LevelM15: Level0
			{
				angle = -15;
			};
			class LevelP20: Level0
			{
				angle = 20;
			};
			class LevelM20: Level0
			{
				angle = -20;
			};
			class LevelP25: Level0
			{
				angle = 25;
			};
			class LevelM25: Level0
			{
				angle = -25;
			};
			class LevelP30: Level0
			{
				angle = 30;
			};
			class LevelM30: Level0
			{
				angle = -30;
			};
			class LevelP40: Level0
			{
				angle = 40;
			};
			class LevelM40: Level0
			{
				angle = -40;
			};
			class LevelP50: Level0
			{
				angle = 50;
			};
			class LevelM50: Level0
			{
				angle = -50;
			};
			class LevelP60: Level0
			{
				angle = 60;
			};
			class LevelM60: Level0
			{
				angle = -60;
			};
			class LevelP70: Level0
			{
				angle = 70;
			};
			class LevelM70: Level0
			{
				angle = -70;
			};
			class LevelP80: Level0
			{
				angle = 80;
			};
			class LevelM80: Level0
			{
				angle = -80;
			};
			class LevelP90: Level0
			{
				angle = 90;
			};
			class LevelM90: Level0
			{
				angle = -90;
			};
		};
		class Draw
		{
			alpha = "user3";
			color[] = {"user0", "user1", "user2"};
			condition = "on";
			class Cross
			{
				type = "line";
				width = 3;
				points[] =
				{
					{"Boresight", {-0.03, 0}, 1},
					{"Boresight", {-0.01, 0}, 1},
					{},
					{"Boresight", {0.01, 0}, 1},
					{"Boresight", {0.03, 0}, 1},
					{},
					{"Boresight", {0, 0.01}, 1},
					{"Boresight", {0, 0.03}, 1}
				};
			};
			class FlightPath
			{
				type = "line";
				width = 4;
				points[] =
				{
					{"Velocity", 1, "Limit", 1, {0, -0.01762}, 1},
					{"Velocity", 1, "Limit", 1, {0.011, -0.01526}, 1},
					{"Velocity", 1, "Limit", 1, {0.01905, -0.00881}, 1},
					{"Velocity", 1, "Limit", 1, {0.022, 0}, 1},
					{"Velocity", 1, "Limit", 1, {0.01905, 0.00881}, 1},
					{"Velocity", 1, "Limit", 1, {0.011, 0.01526}, 1},
					{"Velocity", 1, "Limit", 1, {0, 0.01762}, 1},
					{"Velocity", 1, "Limit", 1, {-0.011, 0.01526}, 1},
					{"Velocity", 1, "Limit", 1, {-0.01905, 0.00881}, 1},
					{"Velocity", 1, "Limit", 1, {-0.022, 0}, 1},
					{"Velocity", 1, "Limit", 1, {-0.01905, -0.00881}, 1},
					{"Velocity", 1, "Limit", 1, {-0.011, -0.01526}, 1},
					{"Velocity", 1, "Limit", 1, {0, -0.01762}, 1},
					{},
					{"Velocity", 1, "Limit", 1, {-0.06, 0}, 1},
					{"Velocity", 1, "Limit", 1, {-0.022, 0}, 1},
					{},
					{"Velocity", 1, "Limit", 1, {0.022, 0}, 1},
					{"Velocity", 1, "Limit", 1, {0.06, 0}, 1},
					{},
					{"Velocity", 1, "Limit", 1, {0, -0.03605}, 1},
					{"Velocity", 1, "Limit", 1, {0, -0.01762}, 1}
				};
			};
			class Horizon
			{
				clipTL[] = {0, 0.17};
				clipBR[] = {1, 0.8};
				class Dimmed
				{
					class Level0
					{
						type = "line";
						width = 3;
						points[] =
						{
							{"Level0", {-0.3, 0}, 1},
							{"Level0", {-0.08, 0}, 1},
							{},
							{"Level0", {0.08, 0}, 1},
							{"Level0", {0.3, 0}, 1}
						};
					};
					class LevelP5
					{
						type = "line";
						width = 2;
						points[] =
						{
							{"LevelP5", {-0.2, 0.03}, 1},
							{"LevelP5", {-0.2, 0}, 1},
							{"LevelP5", {-0.08, 0}, 1},
							{},
							{"LevelP5", {0.2, 0.03}, 1},
							{"LevelP5", {0.2, 0}, 1},
							{"LevelP5", {0.08, 0}, 1}
						};
					};
					class ValLevelP5
					{
						type = "text";
						source = "static";
						align = "right";
						scale = 1;
						sourceScale = 1;
						text = "5";
						pos[] = {"LevelP5", {0.21, -0.02}, 1};
						right[] = {"LevelP5", {0.254, -0.02}, 1};
						down[] = {"LevelP5", {0.21, 0.02}, 1};
					};
					class LevelM5
					{
						type = "line";
						width = 2;
						points[] =
						{
							{"LevelM5", {-0.2, -0.03}, 1},
							{"LevelM5", {-0.2, 0}, 1},
							{"LevelM5", {-0.16, 0}, 1},
							{},
							{"LevelM5", {-0.14, 0}, 1},
							{"LevelM5", {-0.11, 0}, 1},
							{},
							{"LevelM5", {-0.1, 0}, 1},
							{"LevelM5", {-0.08, 0}, 1},
							{},
							{"LevelM5", {0.2, -0.03}, 1},
							{"LevelM5", {0.2, 0}, 1},
							{"LevelM5", {0.16, 0}, 1},
							{},
							{"LevelM5", {0.14, 0}, 1},
							{"LevelM5", {0.11, 0}, 1},
							{},
							{"LevelM5", {0.1, 0}, 1},
							{"LevelM5", {0.08, 0}, 1}
						};
					};
					class ValLevelM5
					{
						type = "text";
						source = "static";
						align = "right";
						scale = 1;
						sourceScale = 1;
						text = "5";
						pos[] = {"LevelM5", {0.21, -0.02}, 1};
						right[] = {"LevelM5", {0.254, -0.02}, 1};
						down[] = {"LevelM5", {0.21, 0.02}, 1};
					};
					class LevelP10
					{
						type = "line";
						width = 2;
						points[] =
						{
							{"LevelP10", {-0.2, 0.03}, 1},
							{"LevelP10", {-0.2, 0}, 1},
							{"LevelP10", {-0.08, 0}, 1},
							{},
							{"LevelP10", {0.2, 0.03}, 1},
							{"LevelP10", {0.2, 0}, 1},
							{"LevelP10", {0.08, 0}, 1}
						};
					};
					class ValLevelP10
					{
						type = "text";
						source = "static";
						align = "right";
						scale = 1;
						sourceScale = 1;
						text = "10";
						pos[] = {"LevelP10", {0.21, -0.02}, 1};
						right[] = {"LevelP10", {0.254, -0.02}, 1};
						down[] = {"LevelP10", {0.21, 0.02}, 1};
					};
					class LevelM10
					{
						type = "line";
						width = 2;
						points[] =
						{
							{"LevelM10", {-0.2, -0.03}, 1},
							{"LevelM10", {-0.2, 0}, 1},
							{"LevelM10", {-0.16, 0}, 1},
							{},
							{"LevelM10", {-0.14, 0}, 1},
							{"LevelM10", {-0.11, 0}, 1},
							{},
							{"LevelM10", {-0.1, 0}, 1},
							{"LevelM10", {-0.08, 0}, 1},
							{},
							{"LevelM10", {0.2, -0.03}, 1},
							{"LevelM10", {0.2, 0}, 1},
							{"LevelM10", {0.16, 0}, 1},
							{},
							{"LevelM10", {0.14, 0}, 1},
							{"LevelM10", {0.11, 0}, 1},
							{},
							{"LevelM10", {0.1, 0}, 1},
							{"LevelM10", {0.08, 0}, 1}
						};
					};
					class ValLevelM10
					{
						type = "text";
						source = "static";
						align = "right";
						scale = 1;
						sourceScale = 1;
						text = "10";
						pos[] = {"LevelM10", {0.21, -0.02}, 1};
						right[] = {"LevelM10", {0.254, -0.02}, 1};
						down[] = {"LevelM10", {0.21, 0.02}, 1};
					};
					class LevelP15
					{
						type = "line";
						width = 2;
						points[] =
						{
							{"LevelP15", {-0.2, 0.03}, 1},
							{"LevelP15", {-0.2, 0}, 1},
							{"LevelP15", {-0.08, 0}, 1},
							{},
							{"LevelP15", {0.2, 0.03}, 1},
							{"LevelP15", {0.2, 0}, 1},
							{"LevelP15", {0.08, 0}, 1}
						};
					};
					class ValLevelP15
					{
						type = "text";
						source = "static";
						align = "right";
						scale = 1;
						sourceScale = 1;
						text = "15";
						pos[] = {"LevelP15", {0.21, -0.02}, 1};
						right[] = {"LevelP15", {0.254, -0.02}, 1};
						down[] = {"LevelP15", {0.21, 0.02}, 1};
					};
					class LevelM15
					{
						type = "line";
						width = 2;
						points[] =
						{
							{"LevelM15", {-0.2, -0.03}, 1},
							{"LevelM15", {-0.2, 0}, 1},
							{"LevelM15", {-0.16, 0}, 1},
							{},
							{"LevelM15", {-0.14, 0}, 1},
							{"LevelM15", {-0.11, 0}, 1},
							{},
							{"LevelM15", {-0.1, 0}, 1},
							{"LevelM15", {-0.08, 0}, 1},
							{},
							{"LevelM15", {0.2, -0.03}, 1},
							{"LevelM15", {0.2, 0}, 1},
							{"LevelM15", {0.16, 0}, 1},
							{},
							{"LevelM15", {0.14, 0}, 1},
							{"LevelM15", {0.11, 0}, 1},
							{},
							{"LevelM15", {0.1, 0}, 1},
							{"LevelM15", {0.08, 0}, 1}
						};
					};
					class ValLevelM15
					{
						type = "text";
						source = "static";
						align = "right";
						scale = 1;
						sourceScale = 1;
						text = "15";
						pos[] = {"LevelM15", {0.21, -0.02}, 1};
						right[] = {"LevelM15", {0.254, -0.02}, 1};
						down[] = {"LevelM15", {0.21, 0.02}, 1};
					};
					class LevelP20
					{
						type = "line";
						width = 2;
						points[] =
						{
							{"LevelP20", {-0.2, 0.03}, 1},
							{"LevelP20", {-0.2, 0}, 1},
							{"LevelP20", {-0.08, 0}, 1},
							{},
							{"LevelP20", {0.2, 0.03}, 1},
							{"LevelP20", {0.2, 0}, 1},
							{"LevelP20", {0.08, 0}, 1}
						};
					};
					class ValLevelP20
					{
						type = "text";
						source = "static";
						align = "right";
						scale = 1;
						sourceScale = 1;
						text = "20";
						pos[] = {"LevelP20", {0.21, -0.02}, 1};
						right[] = {"LevelP20", {0.254, -0.02}, 1};
						down[] = {"LevelP20", {0.21, 0.02}, 1};
					};
					class LevelM20
					{
						type = "line";
						width = 2;
						points[] =
						{
							{"LevelM20", {-0.2, -0.03}, 1},
							{"LevelM20", {-0.2, 0}, 1},
							{"LevelM20", {-0.16, 0}, 1},
							{},
							{"LevelM20", {-0.14, 0}, 1},
							{"LevelM20", {-0.11, 0}, 1},
							{},
							{"LevelM20", {-0.1, 0}, 1},
							{"LevelM20", {-0.08, 0}, 1},
							{},
							{"LevelM20", {0.2, -0.03}, 1},
							{"LevelM20", {0.2, 0}, 1},
							{"LevelM20", {0.16, 0}, 1},
							{},
							{"LevelM20", {0.14, 0}, 1},
							{"LevelM20", {0.11, 0}, 1},
							{},
							{"LevelM20", {0.1, 0}, 1},
							{"LevelM20", {0.08, 0}, 1}
						};
					};
					class ValLevelM20
					{
						type = "text";
						source = "static";
						align = "right";
						scale = 1;
						sourceScale = 1;
						text = "20";
						pos[] = {"LevelM20", {0.21, -0.02}, 1};
						right[] = {"LevelM20", {0.254, -0.02}, 1};
						down[] = {"LevelM20", {0.21, 0.02}, 1};
					};
					class LevelP25
					{
						type = "line";
						width = 2;
						points[] =
						{
							{"LevelP25", {-0.2, 0.03}, 1},
							{"LevelP25", {-0.2, 0}, 1},
							{"LevelP25", {-0.08, 0}, 1},
							{},
							{"LevelP25", {0.2, 0.03}, 1},
							{"LevelP25", {0.2, 0}, 1},
							{"LevelP25", {0.08, 0}, 1}
						};
					};
					class ValLevelP25
					{
						type = "text";
						source = "static";
						align = "right";
						scale = 1;
						sourceScale = 1;
						text = "25";
						pos[] = {"LevelP25", {0.21, -0.02}, 1};
						right[] = {"LevelP25", {0.254, -0.02}, 1};
						down[] = {"LevelP25", {0.21, 0.02}, 1};
					};
					class LevelM25
					{
						type = "line";
						width = 2;
						points[] =
						{
							{"LevelM25", {-0.2, -0.03}, 1},
							{"LevelM25", {-0.2, 0}, 1},
							{"LevelM25", {-0.16, 0}, 1},
							{},
							{"LevelM25", {-0.14, 0}, 1},
							{"LevelM25", {-0.11, 0}, 1},
							{},
							{"LevelM25", {-0.1, 0}, 1},
							{"LevelM25", {-0.08, 0}, 1},
							{},
							{"LevelM25", {0.2, -0.03}, 1},
							{"LevelM25", {0.2, 0}, 1},
							{"LevelM25", {0.16, 0}, 1},
							{},
							{"LevelM25", {0.14, 0}, 1},
							{"LevelM25", {0.11, 0}, 1},
							{},
							{"LevelM25", {0.1, 0}, 1},
							{"LevelM25", {0.08, 0}, 1}
						};
					};
					class ValLevelM25
					{
						type = "text";
						source = "static";
						align = "right";
						scale = 1;
						sourceScale = 1;
						text = "25";
						pos[] = {"LevelM25", {0.21, -0.02}, 1};
						right[] = {"LevelM25", {0.254, -0.02}, 1};
						down[] = {"LevelM25", {0.21, 0.02}, 1};
					};
					class LevelP30
					{
						type = "line";
						width = 2;
						points[] =
						{
							{"LevelP30", {-0.2, 0.03}, 1},
							{"LevelP30", {-0.2, 0}, 1},
							{"LevelP30", {-0.08, 0}, 1},
							{},
							{"LevelP30", {0.2, 0.03}, 1},
							{"LevelP30", {0.2, 0}, 1},
							{"LevelP30", {0.08, 0}, 1}
						};
					};
					class ValLevelP30
					{
						type = "text";
						source = "static";
						align = "right";
						scale = 1;
						sourceScale = 1;
						text = "30";
						pos[] = {"LevelP30", {0.21, -0.02}, 1};
						right[] = {"LevelP30", {0.254, -0.02}, 1};
						down[] = {"LevelP30", {0.21, 0.02}, 1};
					};
					class LevelM30
					{
						type = "line";
						width = 2;
						points[] =
						{
							{"LevelM30", {-0.2, -0.03}, 1},
							{"LevelM30", {-0.2, 0}, 1},
							{"LevelM30", {-0.16, 0}, 1},
							{},
							{"LevelM30", {-0.14, 0}, 1},
							{"LevelM30", {-0.11, 0}, 1},
							{},
							{"LevelM30", {-0.1, 0}, 1},
							{"LevelM30", {-0.08, 0}, 1},
							{},
							{"LevelM30", {0.2, -0.03}, 1},
							{"LevelM30", {0.2, 0}, 1},
							{"LevelM30", {0.16, 0}, 1},
							{},
							{"LevelM30", {0.14, 0}, 1},
							{"LevelM30", {0.11, 0}, 1},
							{},
							{"LevelM30", {0.1, 0}, 1},
							{"LevelM30", {0.08, 0}, 1}
						};
					};
					class ValLevelM30
					{
						type = "text";
						source = "static";
						align = "right";
						scale = 1;
						sourceScale = 1;
						text = "30";
						pos[] = {"LevelM30", {0.21, -0.02}, 1};
						right[] = {"LevelM30", {0.254, -0.02}, 1};
						down[] = {"LevelM30", {0.21, 0.02}, 1};
					};
					class LevelP40
					{
						type = "line";
						width = 2;
						points[] =
						{
							{"LevelP40", {-0.2, 0.03}, 1},
							{"LevelP40", {-0.2, 0}, 1},
							{"LevelP40", {-0.08, 0}, 1},
							{},
							{"LevelP40", {0.2, 0.03}, 1},
							{"LevelP40", {0.2, 0}, 1},
							{"LevelP40", {0.08, 0}, 1}
						};
					};
					class ValLevelP40
					{
						type = "text";
						source = "static";
						align = "right";
						scale = 1;
						sourceScale = 1;
						text = "40";
						pos[] = {"LevelP40", {0.21, -0.02}, 1};
						right[] = {"LevelP40", {0.254, -0.02}, 1};
						down[] = {"LevelP40", {0.21, 0.02}, 1};
					};
					class LevelM40
					{
						type = "line";
						width = 2;
						points[] =
						{
							{"LevelM40", {-0.2, -0.03}, 1},
							{"LevelM40", {-0.2, 0}, 1},
							{"LevelM40", {-0.16, 0}, 1},
							{},
							{"LevelM40", {-0.14, 0}, 1},
							{"LevelM40", {-0.11, 0}, 1},
							{},
							{"LevelM40", {-0.1, 0}, 1},
							{"LevelM40", {-0.08, 0}, 1},
							{},
							{"LevelM40", {0.2, -0.03}, 1},
							{"LevelM40", {0.2, 0}, 1},
							{"LevelM40", {0.16, 0}, 1},
							{},
							{"LevelM40", {0.14, 0}, 1},
							{"LevelM40", {0.11, 0}, 1},
							{},
							{"LevelM40", {0.1, 0}, 1},
							{"LevelM40", {0.08, 0}, 1}
						};
					};
					class ValLevelM40
					{
						type = "text";
						source = "static";
						align = "right";
						scale = 1;
						sourceScale = 1;
						text = "40";
						pos[] = {"LevelM40", {0.21, -0.02}, 1};
						right[] = {"LevelM40", {0.254, -0.02}, 1};
						down[] = {"LevelM40", {0.21, 0.02}, 1};
					};
					class LevelP50
					{
						type = "line";
						width = 2;
						points[] =
						{
							{"LevelP50", {-0.2, 0.03}, 1},
							{"LevelP50", {-0.2, 0}, 1},
							{"LevelP50", {-0.08, 0}, 1},
							{},
							{"LevelP50", {0.2, 0.03}, 1},
							{"LevelP50", {0.2, 0}, 1},
							{"LevelP50", {0.08, 0}, 1}
						};
					};
					class ValLevelP50
					{
						type = "text";
						source = "static";
						align = "right";
						scale = 1;
						sourceScale = 1;
						text = "50";
						pos[] = {"LevelP50", {0.21, -0.02}, 1};
						right[] = {"LevelP50", {0.254, -0.02}, 1};
						down[] = {"LevelP50", {0.21, 0.02}, 1};
					};
					class LevelM50
					{
						type = "line";
						width = 2;
						points[] =
						{
							{"LevelM50", {-0.2, -0.03}, 1},
							{"LevelM50", {-0.2, 0}, 1},
							{"LevelM50", {-0.16, 0}, 1},
							{},
							{"LevelM50", {-0.14, 0}, 1},
							{"LevelM50", {-0.11, 0}, 1},
							{},
							{"LevelM50", {-0.1, 0}, 1},
							{"LevelM50", {-0.08, 0}, 1},
							{},
							{"LevelM50", {0.2, -0.03}, 1},
							{"LevelM50", {0.2, 0}, 1},
							{"LevelM50", {0.16, 0}, 1},
							{},
							{"LevelM50", {0.14, 0}, 1},
							{"LevelM50", {0.11, 0}, 1},
							{},
							{"LevelM50", {0.1, 0}, 1},
							{"LevelM50", {0.08, 0}, 1}
						};
					};
					class ValLevelM50
					{
						type = "text";
						source = "static";
						align = "right";
						scale = 1;
						sourceScale = 1;
						text = "50";
						pos[] = {"LevelM50", {0.21, -0.02}, 1};
						right[] = {"LevelM50", {0.254, -0.02}, 1};
						down[] = {"LevelM50", {0.21, 0.02}, 1};
					};
					class LevelP60
					{
						type = "line";
						width = 2;
						points[] =
						{
							{"LevelP60", {-0.2, 0.03}, 1},
							{"LevelP60", {-0.2, 0}, 1},
							{"LevelP60", {-0.08, 0}, 1},
							{},
							{"LevelP60", {0.2, 0.03}, 1},
							{"LevelP60", {0.2, 0}, 1},
							{"LevelP60", {0.08, 0}, 1}
						};
					};
					class ValLevelP60
					{
						type = "text";
						source = "static";
						align = "right";
						scale = 1;
						sourceScale = 1;
						text = "60";
						pos[] = {"LevelP60", {0.21, -0.02}, 1};
						right[] = {"LevelP60", {0.254, -0.02}, 1};
						down[] = {"LevelP60", {0.21, 0.02}, 1};
					};
					class LevelM60
					{
						type = "line";
						width = 2;
						points[] =
						{
							{"LevelM60", {-0.2, -0.03}, 1},
							{"LevelM60", {-0.2, 0}, 1},
							{"LevelM60", {-0.16, 0}, 1},
							{},
							{"LevelM60", {-0.14, 0}, 1},
							{"LevelM60", {-0.11, 0}, 1},
							{},
							{"LevelM60", {-0.1, 0}, 1},
							{"LevelM60", {-0.08, 0}, 1},
							{},
							{"LevelM60", {0.2, -0.03}, 1},
							{"LevelM60", {0.2, 0}, 1},
							{"LevelM60", {0.16, 0}, 1},
							{},
							{"LevelM60", {0.14, 0}, 1},
							{"LevelM60", {0.11, 0}, 1},
							{},
							{"LevelM60", {0.1, 0}, 1},
							{"LevelM60", {0.08, 0}, 1}
						};
					};
					class ValLevelM60
					{
						type = "text";
						source = "static";
						align = "right";
						scale = 1;
						sourceScale = 1;
						text = "60";
						pos[] = {"LevelM60", {0.21, -0.02}, 1};
						right[] = {"LevelM60", {0.254, -0.02}, 1};
						down[] = {"LevelM60", {0.21, 0.02}, 1};
					};
					class LevelP70
					{
						type = "line";
						width = 2;
						points[] =
						{
							{"LevelP70", {-0.2, 0.03}, 1},
							{"LevelP70", {-0.2, 0}, 1},
							{"LevelP70", {-0.08, 0}, 1},
							{},
							{"LevelP70", {0.2, 0.03}, 1},
							{"LevelP70", {0.2, 0}, 1},
							{"LevelP70", {0.08, 0}, 1}
						};
					};
					class ValLevelP70
					{
						type = "text";
						source = "static";
						align = "right";
						scale = 1;
						sourceScale = 1;
						text = "70";
						pos[] = {"LevelP70", {0.21, -0.02}, 1};
						right[] = {"LevelP70", {0.254, -0.02}, 1};
						down[] = {"LevelP70", {0.21, 0.02}, 1};
					};
					class LevelM70
					{
						type = "line";
						width = 2;
						points[] =
						{
							{"LevelM70", {-0.2, -0.03}, 1},
							{"LevelM70", {-0.2, 0}, 1},
							{"LevelM70", {-0.16, 0}, 1},
							{},
							{"LevelM70", {-0.14, 0}, 1},
							{"LevelM70", {-0.11, 0}, 1},
							{},
							{"LevelM70", {-0.1, 0}, 1},
							{"LevelM70", {-0.08, 0}, 1},
							{},
							{"LevelM70", {0.2, -0.03}, 1},
							{"LevelM70", {0.2, 0}, 1},
							{"LevelM70", {0.16, 0}, 1},
							{},
							{"LevelM70", {0.14, 0}, 1},
							{"LevelM70", {0.11, 0}, 1},
							{},
							{"LevelM70", {0.1, 0}, 1},
							{"LevelM70", {0.08, 0}, 1}
						};
					};
					class ValLevelM70
					{
						type = "text";
						source = "static";
						align = "right";
						scale = 1;
						sourceScale = 1;
						text = "70";
						pos[] = {"LevelM70", {0.21, -0.02}, 1};
						right[] = {"LevelM70", {0.254, -0.02}, 1};
						down[] = {"LevelM70", {0.21, 0.02}, 1};
					};
					class LevelP80
					{
						type = "line";
						width = 2;
						points[] =
						{
							{"LevelP80", {-0.2, 0.03}, 1},
							{"LevelP80", {-0.2, 0}, 1},
							{"LevelP80", {-0.08, 0}, 1},
							{},
							{"LevelP80", {0.2, 0.03}, 1},
							{"LevelP80", {0.2, 0}, 1},
							{"LevelP80", {0.08, 0}, 1}
						};
					};
					class ValLevelP80
					{
						type = "text";
						source = "static";
						align = "right";
						scale = 1;
						sourceScale = 1;
						text = "80";
						pos[] = {"LevelP80", {0.21, -0.02}, 1};
						right[] = {"LevelP80", {0.254, -0.02}, 1};
						down[] = {"LevelP80", {0.21, 0.02}, 1};
					};
					class LevelM80
					{
						type = "line";
						width = 2;
						points[] =
						{
							{"LevelM80", {-0.2, -0.03}, 1},
							{"LevelM80", {-0.2, 0}, 1},
							{"LevelM80", {-0.16, 0}, 1},
							{},
							{"LevelM80", {-0.14, 0}, 1},
							{"LevelM80", {-0.11, 0}, 1},
							{},
							{"LevelM80", {-0.1, 0}, 1},
							{"LevelM80", {-0.08, 0}, 1},
							{},
							{"LevelM80", {0.2, -0.03}, 1},
							{"LevelM80", {0.2, 0}, 1},
							{"LevelM80", {0.16, 0}, 1},
							{},
							{"LevelM80", {0.14, 0}, 1},
							{"LevelM80", {0.11, 0}, 1},
							{},
							{"LevelM80", {0.1, 0}, 1},
							{"LevelM80", {0.08, 0}, 1}
						};
					};
					class ValLevelM80
					{
						type = "text";
						source = "static";
						align = "right";
						scale = 1;
						sourceScale = 1;
						text = "80";
						pos[] = {"LevelM80", {0.21, -0.02}, 1};
						right[] = {"LevelM80", {0.254, -0.02}, 1};
						down[] = {"LevelM80", {0.21, 0.02}, 1};
					};
					class LevelP90
					{
						type = "line";
						width = 2;
						points[] =
						{
							{"LevelP90", {-0.2, 0.03}, 1},
							{"LevelP90", {-0.2, 0}, 1},
							{"LevelP90", {-0.08, 0}, 1},
							{},
							{"LevelP90", {0.2, 0.03}, 1},
							{"LevelP90", {0.2, 0}, 1},
							{"LevelP90", {0.08, 0}, 1}
						};
					};
					class ValLevelP90
					{
						type = "text";
						source = "static";
						align = "right";
						scale = 1;
						sourceScale = 1;
						text = "90";
						pos[] = {"LevelP90", {0.21, -0.02}, 1};
						right[] = {"LevelP90", {0.254, -0.02}, 1};
						down[] = {"LevelP90", {0.21, 0.02}, 1};
					};
					class LevelM90
					{
						type = "line";
						width = 2;
						points[] =
						{
							{"LevelM90", {-0.2, -0.03}, 1},
							{"LevelM90", {-0.2, 0}, 1},
							{"LevelM90", {-0.16, 0}, 1},
							{},
							{"LevelM90", {-0.14, 0}, 1},
							{"LevelM90", {-0.11, 0}, 1},
							{},
							{"LevelM90", {-0.1, 0}, 1},
							{"LevelM90", {-0.08, 0}, 1},
							{},
							{"LevelM90", {0.2, -0.03}, 1},
							{"LevelM90", {0.2, 0}, 1},
							{"LevelM90", {0.16, 0}, 1},
							{},
							{"LevelM90", {0.14, 0}, 1},
							{"LevelM90", {0.11, 0}, 1},
							{},
							{"LevelM90", {0.1, 0}, 1},
							{"LevelM90", {0.08, 0}, 1}
						};
					};
					class ValLevelM90
					{
						type = "text";
						source = "static";
						align = "right";
						scale = 1;
						sourceScale = 1;
						text = "90";
						pos[] = {"LevelM90", {0.21, -0.02}, 1};
						right[] = {"LevelM90", {0.254, -0.02}, 1};
						down[] = {"LevelM90", {0.21, 0.02}, 1};
					};
				};
			};
			class Speed
			{
				type = "text";
				source = "speed";
				align = "right";
				scale = 1;
				sourceScale = 3.6;
				pos[] = {{0.02, 0.17}, 1};
				right[] = {{0.0805, 0.17}, 1};
				down[] = {{0.02, 0.225}, 1};
			};
			class MachText
			{
				type = "text";
				source = "static";
				align = "right";
				scale = 1;
				sourceScale = 1;
				text = "М";
				pos[] = {{0.02, 0.235}, 1};
				right[] = {{0.0695, 0.235}, 1};
				down[] = {{0.02, 0.28}, 1};
			};
			class Mach
			{
				type = "text";
				source = "speed";
				align = "right";
				scale = 1;
				sourceScale = 0.00294;
				sourceLength = 1;
				sourcePrecision = 2;
				pos[] = {{0.08, 0.235}, 1};
				right[] = {{0.1295, 0.235}, 1};
				down[] = {{0.08, 0.28}, 1};
			};
			class Altitude
			{
				type = "text";
				source = "altitudeASL";
				align = "left";
				scale = 1;
				sourceScale = 1;
				pos[] = {{0.98, 0.17}, 1};
				right[] = {{1.0405, 0.17}, 1};
				down[] = {{0.98, 0.225}, 1};
			};
			class RadarAlt
			{
				type = "text";
				source = "altitudeAGL";
				align = "left";
				scale = 1;
				sourceScale = 1;
				pos[] = {{0.92, 0.235}, 1};
				right[] = {{0.9695, 0.235}, 1};
				down[] = {{0.92, 0.28}, 1};
			};
			class RadarAltText
			{
				type = "text";
				source = "static";
				align = "left";
				scale = 1;
				sourceScale = 1;
				text = "Р";
				pos[] = {{0.98, 0.235}, 1};
				right[] = {{1.0295, 0.235}, 1};
				down[] = {{0.98, 0.28}, 1};
			};
			class Climb
			{
				type = "text";
				source = "vspeed";
				align = "left";
				scale = 1;
				sourceScale = 1;
				pos[] = {{0.98, 0.29}, 1};
				right[] = {{1.0295, 0.29}, 1};
				down[] = {{0.98, 0.335}, 1};
			};
			class GText
			{
				type = "text";
				source = "static";
				align = "right";
				scale = 1;
				sourceScale = 1;
				text = "П";
				pos[] = {{0.02, 0.29}, 1};
				right[] = {{0.0695, 0.29}, 1};
				down[] = {{0.02, 0.335}, 1};
			};
			class G
			{
				type = "text";
				source = "gmeter";
				align = "right";
				scale = 1;
				sourceScale = 1;
				sourceLength = 1;
				sourcePrecision = 1;
				pos[] = {{0.08, 0.29}, 1};
				right[] = {{0.1295, 0.29}, 1};
				down[] = {{0.08, 0.335}, 1};
			};
			class HeadingScale
			{
				type = "scale";
				horizontal = 1;
				source = "heading";
				sourceScale = 0.1;
				width = 3;
				NeverEatSeaWeed = 1;
				top = 0.25;
				center = 0.5;
				bottom = 0.75;
				lineXleft = 0.925;
				lineYright = 0.915;
				lineXleftMajor = 0.925;
				lineYrightMajor = 0.905;
				majorLineEach = 2;
				numberEach = 2;
				step = 0.5;
				stepSize = 0.0431;
				align = "center";
				scale = 1;
				pos[] = {0.25, 0.93};
				right[] = {0.3, 0.93};
				down[] = {0.25, 0.975};
			};
			class HeadingMark
			{
				type = "line";
				width = 3;
				points[] =
				{
					{{0.485, 0.885}, 1},
					{{0.5, 0.9}, 1},
					{{0.515, 0.885}, 1}
				};
			};
			class GunGroup
			{
				type = "group";
				condition = "mgun";
				class GunName
				{
					type = "text";
					source = "static";
					align = "right";
					scale = 1;
					sourceScale = 1;
					text = "ГШ";
					pos[] = {{0.02, 0.8}, 1};
					right[] = {{0.07, 0.8}, 1};
					down[] = {{0.02, 0.85}, 1};
				};
			};
			class PylonGroup
			{
				type = "group";
				condition = "1-mgun";
				class PylonName1
				{
					type = "pylonicon";
					name = "rhs_rus_ammoname_right";
					pos[] = {{0.025, 0.78}, 1};
					pylon = 1;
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
			class Ammo
			{
				type = "text";
				source = "ammo";
				align = "right";
				scale = 1;
				sourceScale = 1;
				pos[] = {{0.02, 0.855}, 1};
				right[] = {{0.07, 0.855}, 1};
				down[] = {{0.02, 0.905}, 1};
			};
			class CMText
			{
				type = "text";
				source = "static";
				align = "left";
				scale = 1;
				sourceScale = 1;
				text = "ЛТЦ";
				pos[] = {{0.98, 0.8}, 1};
				right[] = {{1.03, 0.8}, 1};
				down[] = {{0.98, 0.85}, 1};
			};
			class CMAmmo
			{
				type = "text";
				source = "cmammo";
				align = "left";
				scale = 1;
				sourceScale = 1;
				pos[] = {{0.98, 0.855}, 1};
				right[] = {{1.03, 0.855}, 1};
				down[] = {{0.98, 0.905}, 1};
			};
			class RadarOn
			{
				type = "group";
				condition = "activeSensorsOn";
				class RadarOnText
				{
					type = "text";
					source = "static";
					align = "right";
					scale = 1;
					sourceScale = 1;
					text = "РЛ";
					pos[] = {{0.02, 0.35}, 1};
					right[] = {{0.07, 0.35}, 1};
					down[] = {{0.02, 0.4}, 1};
				};
			};
			class GunCCIP
			{
				type = "group";
				condition = "-2+(mgun+rocket)*ImpactDistance";
				class Circle
				{
					type = "line";
					width = 4;
					points[] =
					{
						{"ImpactPointRelative", {0, -0.04806}, 1},
						{"ImpactPointRelative", {0.01553, -0.04642}, 1},
						{"ImpactPointRelative", {0.03, -0.04162}, 1},
						{"ImpactPointRelative", {0.04243, -0.03398}, 1},
						{"ImpactPointRelative", {0.05196, -0.02403}, 1},
						{"ImpactPointRelative", {0.05796, -0.01244}, 1},
						{"ImpactPointRelative", {0.06, 0}, 1},
						{"ImpactPointRelative", {0.05796, 0.01244}, 1},
						{"ImpactPointRelative", {0.05196, 0.02403}, 1},
						{"ImpactPointRelative", {0.04243, 0.03398}, 1},
						{"ImpactPointRelative", {0.03, 0.04162}, 1},
						{"ImpactPointRelative", {0.01553, 0.04642}, 1},
						{"ImpactPointRelative", {0, 0.04806}, 1},
						{"ImpactPointRelative", {-0.01553, 0.04642}, 1},
						{"ImpactPointRelative", {-0.03, 0.04162}, 1},
						{"ImpactPointRelative", {-0.04243, 0.03398}, 1},
						{"ImpactPointRelative", {-0.05196, 0.02403}, 1},
						{"ImpactPointRelative", {-0.05796, 0.01244}, 1},
						{"ImpactPointRelative", {-0.06, 0}, 1},
						{"ImpactPointRelative", {-0.05796, -0.01244}, 1},
						{"ImpactPointRelative", {-0.05196, -0.02403}, 1},
						{"ImpactPointRelative", {-0.04243, -0.03398}, 1},
						{"ImpactPointRelative", {-0.03, -0.04162}, 1},
						{"ImpactPointRelative", {-0.01553, -0.04642}, 1},
						{"ImpactPointRelative", {0, -0.04806}, 1},
						{},
						{"ImpactPointRelative", {-0.005, 0}, 1},
						{"ImpactPointRelative", {0.005, 0}, 1},
						{},
						{"ImpactPointRelative", {0, -0.00401}, 1},
						{"ImpactPointRelative", {0, 0.00401}, 1}
					};
				};
				class Distance
				{
					type = "text";
					source = "ImpactDistance";
					align = "center";
					scale = 1;
					sourceScale = 0.001;
					sourcePrecision = 1;
					max = 15;
					pos[] = {"ImpactPointRelative", {0, 0.065}, 1};
					right[] = {"ImpactPointRelative", {0.045, 0.065}, 1};
					down[] = {"ImpactPointRelative", {0, 0.11}, 1};
				};
			};
			class BombCCIP
			{
				type = "group";
				condition = "bomb";
				class Circle
				{
					type = "line";
					width = 4;
					points[] =
					{
						{"ImpactPoint", {0, -0.06408}, 1},
						{"ImpactPoint", {0.02071, -0.0619}, 1},
						{"ImpactPoint", {0.04, -0.0555}, 1},
						{"ImpactPoint", {0.05657, -0.04531}, 1},
						{"ImpactPoint", {0.06928, -0.03204}, 1},
						{"ImpactPoint", {0.07727, -0.01659}, 1},
						{"ImpactPoint", {0.08, 0}, 1},
						{"ImpactPoint", {0.07727, 0.01659}, 1},
						{"ImpactPoint", {0.06928, 0.03204}, 1},
						{"ImpactPoint", {0.05657, 0.04531}, 1},
						{"ImpactPoint", {0.04, 0.0555}, 1},
						{"ImpactPoint", {0.02071, 0.0619}, 1},
						{"ImpactPoint", {0, 0.06408}, 1},
						{"ImpactPoint", {-0.02071, 0.0619}, 1},
						{"ImpactPoint", {-0.04, 0.0555}, 1},
						{"ImpactPoint", {-0.05657, 0.04531}, 1},
						{"ImpactPoint", {-0.06928, 0.03204}, 1},
						{"ImpactPoint", {-0.07727, 0.01659}, 1},
						{"ImpactPoint", {-0.08, 0}, 1},
						{"ImpactPoint", {-0.07727, -0.01659}, 1},
						{"ImpactPoint", {-0.06928, -0.03204}, 1},
						{"ImpactPoint", {-0.05657, -0.04531}, 1},
						{"ImpactPoint", {-0.04, -0.0555}, 1},
						{"ImpactPoint", {-0.02071, -0.0619}, 1},
						{"ImpactPoint", {0, -0.06408}, 1},
						{},
						{"ImpactPoint", {-0.02, 0}, 1},
						{"ImpactPoint", {0.02, 0}, 1},
						{},
						{"ImpactPoint", {0, -0.01602}, 1},
						{"ImpactPoint", {0, 0.01602}, 1},
						{},
						{"Velocity", 1, "Limit", 1, {0, 0.01762}, 1},
						{"ImpactPoint", {0, -0.06408}, 1}
					};
				};
				class Distance
				{
					type = "text";
					source = "ImpactDistance";
					align = "center";
					scale = 1;
					sourceScale = 0.001;
					sourcePrecision = 1;
					max = 15;
					pos[] = {"ImpactPoint", {0, 0.08}, 1};
					right[] = {"ImpactPoint", {0.045, 0.08}, 1};
					down[] = {"ImpactPoint", {0, 0.125}, 1};
				};
			};
			class AAMissile
			{
				type = "group";
				condition = "AAmissile";
				class Circle
				{
					type = "line";
					width = 4;
					points[] =
					{
						{"Boresight", {0, -0.05607}, 1},
						{"Boresight", {0.01812, -0.05416}, 1},
						{"Boresight", {0.035, -0.04856}, 1},
						{"Boresight", {0.0495, -0.03965}, 1},
						{"Boresight", {0.06062, -0.02804}, 1},
						{"Boresight", {0.06761, -0.01451}, 1},
						{"Boresight", {0.07, 0}, 1},
						{"Boresight", {0.06761, 0.01451}, 1},
						{"Boresight", {0.06062, 0.02804}, 1},
						{"Boresight", {0.0495, 0.03965}, 1},
						{"Boresight", {0.035, 0.04856}, 1},
						{"Boresight", {0.01812, 0.05416}, 1},
						{"Boresight", {0, 0.05607}, 1},
						{"Boresight", {-0.01812, 0.05416}, 1},
						{"Boresight", {-0.035, 0.04856}, 1},
						{"Boresight", {-0.0495, 0.03965}, 1},
						{"Boresight", {-0.06062, 0.02804}, 1},
						{"Boresight", {-0.06761, 0.01451}, 1},
						{"Boresight", {-0.07, 0}, 1},
						{"Boresight", {-0.06761, -0.01451}, 1},
						{"Boresight", {-0.06062, -0.02804}, 1},
						{"Boresight", {-0.0495, -0.03965}, 1},
						{"Boresight", {-0.035, -0.04856}, 1},
						{"Boresight", {-0.01812, -0.05416}, 1},
						{"Boresight", {0, -0.05607}, 1}
					};
				};
			};
			class ATMissile
			{
				type = "group";
				condition = "ATmissile";
				class Corners
				{
					type = "line";
					width = 4;
					points[] =
					{
						{"Boresight", {-0.045, -0.05607}, 1},
						{"Boresight", {-0.07, -0.05607}, 1},
						{"Boresight", {-0.07, -0.03605}, 1},
						{},
						{"Boresight", {0.045, -0.05607}, 1},
						{"Boresight", {0.07, -0.05607}, 1},
						{"Boresight", {0.07, -0.03605}, 1},
						{},
						{"Boresight", {0.045, 0.05607}, 1},
						{"Boresight", {0.07, 0.05607}, 1},
						{"Boresight", {0.07, 0.03605}, 1},
						{},
						{"Boresight", {-0.045, 0.05607}, 1},
						{"Boresight", {-0.07, 0.05607}, 1},
						{"Boresight", {-0.07, 0.03605}, 1}
					};
				};
			};
			class TargetGroup
			{
				type = "group";
				condition = "TargetHeight>=1";
				class Box
				{
					type = "line";
					width = 4;
					points[] =
					{
						{"Target", 1, "Limit", 1, {0, -0.03605}, 1},
						{"Target", 1, "Limit", 1, {0.045, 0}, 1},
						{"Target", 1, "Limit", 1, {0, 0.03605}, 1},
						{"Target", 1, "Limit", 1, {-0.045, 0}, 1},
						{"Target", 1, "Limit", 1, {0, -0.03605}, 1}
					};
				};
			};
			class Locking
			{
				type = "group";
				condition = "missilelocking";
				blinkingPattern[] = {0.2, 0.5};
				blinkingStartsOn = 1;
				class Text
				{
					type = "text";
					source = "static";
					align = "center";
					scale = 1;
					sourceScale = 1;
					text = "ПР";
					pos[] = {{0.5, 0.7}, 1};
					right[] = {{0.56, 0.7}, 1};
					down[] = {{0.5, 0.76}, 1};
				};
			};
			class Locked
			{
				type = "group";
				condition = "missilelocked";
				class Text
				{
					type = "text";
					source = "static";
					align = "center";
					scale = 1;
					sourceScale = 1;
					text = "ПР";
					pos[] = {{0.5, 0.7}, 1};
					right[] = {{0.56, 0.7}, 1};
					down[] = {{0.5, 0.76}, 1};
				};
			};
			class Incoming
			{
				type = "group";
				condition = "incomingmissile";
				blinkingPattern[] = {0.2, 0.5};
				blinkingStartsOn = 1;
				class Text
				{
					type = "text";
					source = "static";
					align = "center";
					scale = 1;
					sourceScale = 1;
					text = "РАКЕТА";
					pos[] = {{0.5, 0.36}, 1};
					right[] = {{0.56, 0.36}, 1};
					down[] = {{0.5, 0.42}, 1};
				};
			};
			class Stall
			{
				type = "group";
				condition = "stall";
				blinkingPattern[] = {0.2, 0.5};
				blinkingStartsOn = 1;
				class Text
				{
					type = "text";
					source = "static";
					align = "center";
					scale = 1;
					sourceScale = 1;
					text = "СКОРОСТЬ";
					pos[] = {{0.5, 0.43}, 1};
					right[] = {{0.555, 0.43}, 1};
					down[] = {{0.5, 0.485}, 1};
				};
			};
			class PilotCamera
			{
				type = "line";
				width = 2;
				points[] =
				{
					{"PilotCamera", 1, "Limit", 1, {-0.02, -0.01602}, 1},
					{"PilotCamera", 1, "Limit", 1, {-0.02, 0.01602}, 1},
					{},
					{"PilotCamera", 1, "Limit", 1, {0.02, -0.01602}, 1},
					{"PilotCamera", 1, "Limit", 1, {0.02, 0.01602}, 1}
				};
			};
			class Waypoint
			{
				type = "group";
				condition = "wpvalid";
				class Mark
				{
					type = "line";
					width = 2;
					points[] =
					{
						{"WPPoint", 1, "Limit", 1, {-0.02, -0.035}, 1},
						{"WPPoint", 1, "Limit", 1, {0, 0}, 1},
						{"WPPoint", 1, "Limit", 1, {0.02, -0.035}, 1}
					};
				};
				class Dist
				{
					type = "text";
					source = "WPDist";
					align = "center";
					scale = 1;
					sourceScale = 0.001;
					sourcePrecision = 1;
					pos[] = {{0.5, 0.83}, 1};
					right[] = {{0.545, 0.83}, 1};
					down[] = {{0.5, 0.875}, 1};
				};
			};
			class Flaps
			{
				type = "group";
				condition = "flaps";
				class Text
				{
					type = "text";
					source = "static";
					align = "left";
					scale = 1;
					sourceScale = 1;
					text = "ЗАКР";
					pos[] = {{0.98, 0.74}, 1};
					right[] = {{1.03, 0.74}, 1};
					down[] = {{0.98, 0.79}, 1};
				};
			};
			class Landing
			{
				type = "group";
				condition = "ils";
				class Gear
				{
					type = "text";
					source = "static";
					align = "left";
					scale = 1;
					sourceScale = 1;
					text = "ШАССИ";
					pos[] = {{0.98, 0.68}, 1};
					right[] = {{1.03, 0.68}, 1};
					down[] = {{0.98, 0.73}, 1};
				};
				class Glideslope
				{
					type = "line";
					width = 2;
					points[] =
					{
						{"ILS_W", {-0.24, 0}, 1},
						{"ILS_W", {0.24, 0}, 1},
						{},
						{"ILS_W", {-0.24, -0.01602}, 1},
						{"ILS_W", {-0.24, 0.01602}, 1},
						{},
						{"ILS_W", {-0.12, -0.01602}, 1},
						{"ILS_W", {-0.12, 0.01602}, 1},
						{},
						{"ILS_W", {0, -0.01602}, 1},
						{"ILS_W", {0, 0.01602}, 1},
						{},
						{"ILS_W", {0.12, -0.01602}, 1},
						{"ILS_W", {0.12, 0.01602}, 1},
						{},
						{"ILS_W", {0.24, -0.01602}, 1},
						{"ILS_W", {0.24, 0.01602}, 1},
						{},
						{"ILS_H", {0, -0.19225}, 1},
						{"ILS_H", {0, 0.19225}, 1},
						{},
						{"ILS_H", {-0.02, -0.19225}, 1},
						{"ILS_H", {0.02, -0.19225}, 1},
						{},
						{"ILS_H", {-0.02, -0.09612}, 1},
						{"ILS_H", {0.02, -0.09612}, 1},
						{},
						{"ILS_H", {-0.02, 0}, 1},
						{"ILS_H", {0.02, 0}, 1},
						{},
						{"ILS_H", {-0.02, 0.09612}, 1},
						{"ILS_H", {0.02, 0.09612}, 1},
						{},
						{"ILS_H", {-0.02, 0.19225}, 1},
						{"ILS_H", {0.02, 0.19225}, 1}
					};
				};
				class Runway
				{
					type = "line";
					width = 2;
					points[] =
					{
						{"Airport1", 1},
						{"Airport2", 1},
						{"Airport4", 1},
						{"Airport3", 1},
						{"Airport1", 1}
					};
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
