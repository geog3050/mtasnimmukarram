"""Assignment 3: Spatial Overlays and Areal Interpolation.
Complete three functions using ArcPy and pathlib.Path. Prepare and project
copies before analysis; preserve inputs and avoid hardcoded paths or values.
Check input paths, geometry types, fields, coordinate systems, and output names.
Use try/except handling to catch and report errors.
Find and download census boundaries, a census/ACS numeric attribute, and roads (or another dataset with line geometry).
"""

from pathlib import Path
import csv
import arcpy


def hawkid():
    return ["Mirza Md Tasnim Mukarram", "mtasnimmukarram"]


# Problem 1 (20 points)
def prepare_data(input_fc, output_geodatabase, out_coordinate_system,
                 join_table=None, join_field=None, value_field=None):
    """Create or reuse a geodatabase; import and project one feature dataset.
    Use the input base name and return the prepared feature-class path.
    Optionally import one text key and one numeric CSV value and join the value
    to polygon data. Preserve inputs and reject existing output names.
    """
    try:
        input_fc = Path(input_fc)
        output_geodatabase = Path(output_geodatabase)

        # Validate input feature class.
        if not arcpy.Exists(str(input_fc)):
            raise FileNotFoundError(f"Input feature class not found: {input_fc}")

        desc = arcpy.Describe(str(input_fc))

        if desc.shapeType not in ("Point", "Polyline", "Polygon"):
            raise ValueError(f"Unsupported geometry type: {desc.shapeType}")

        in_sr = desc.spatialReference
        if in_sr is None or in_sr.name == "Unknown":
            raise ValueError("Input coordinate system is unknown.")

        # Validate output coordinate system.
        if isinstance(out_coordinate_system, arcpy.SpatialReference):
            out_sr = out_coordinate_system
        else:
            out_sr = arcpy.SpatialReference(out_coordinate_system)

        if out_sr is None or out_sr.name == "Unknown":
            raise ValueError("Output coordinate system is unknown.")

        if out_sr.type != "Projected":
            raise ValueError("Output coordinate system must be projected.")

        if out_sr.linearUnitName.lower() not in ("meter", "metre"):
            raise ValueError("Output coordinate system must use meters.")

        # Optional join arguments must be supplied together.
        join_args = (join_table, join_field, value_field)

        if any(v is not None for v in join_args) and not all(
            v is not None for v in join_args
        ):
            raise ValueError(
                "join_table, join_field, and value_field must be supplied together."
            )

        do_join = all(v is not None for v in join_args)

        if do_join:
            if desc.shapeType != "Polygon":
                raise ValueError("The optional table join requires polygon input.")

            join_table = Path(join_table)

            if not join_table.exists():
                raise FileNotFoundError(f"Join table not found: {join_table}")

            polygon_fields = [f.name for f in arcpy.ListFields(str(input_fc))]
            if join_field not in polygon_fields:
                raise ValueError(
                    f"Join field '{join_field}' not found in polygons."
                )

            with open(join_table, "r", newline="", encoding="utf-8-sig") as f:
                reader = csv.DictReader(f)
                csv_fields = reader.fieldnames or []

            if join_field not in csv_fields:
                raise ValueError(
                    f"Join field '{join_field}' not found in CSV."
                )

            if value_field not in csv_fields:
                raise ValueError(
                    f"Value field '{value_field}' not found in CSV."
                )

        # Create or reuse the output geodatabase.
        if not arcpy.Exists(str(output_geodatabase)):
            output_geodatabase.parent.mkdir(parents=True, exist_ok=True)
            arcpy.management.CreateFileGDB(
                str(output_geodatabase.parent),
                output_geodatabase.name
            )
            print(f"Created geodatabase: {output_geodatabase}")
        else:
            print(f"Using existing geodatabase: {output_geodatabase}")

        # Keep the input base name.
        base_name = input_fc.stem
        output_fc = output_geodatabase / base_name

        if arcpy.Exists(str(output_fc)):
            raise FileExistsError(f"Output already exists: {output_fc}")

        attribute_table = output_geodatabase / f"{base_name}_attributes"
        if do_join and arcpy.Exists(str(attribute_table)):
            raise FileExistsError(
                f"Attribute table already exists: {attribute_table}"
            )

        # Project/copy the feature class.
        arcpy.management.Project(
            str(input_fc),
            str(output_fc),
            out_sr
        )

        print(f"Prepared: {base_name}")
        print(f"  Geometry: {desc.shapeType}")
        print(f"  Input CRS: {in_sr.name}")
        print(f"  Output CRS: {out_sr.name}")

        # Optional CSV import and join.
        if do_join:
            arcpy.management.CreateTable(
                str(output_geodatabase),
                f"{base_name}_attributes"
            )

            polygon_join_field = next(
                f for f in arcpy.ListFields(str(output_fc))
                if f.name == join_field
            )

            text_length = polygon_join_field.length or 50

            arcpy.management.AddField(
                str(attribute_table),
                join_field,
                "TEXT",
                field_length=text_length
            )

            arcpy.management.AddField(
                str(attribute_table),
                value_field,
                "DOUBLE"
            )

            seen_ids = set()

            with open(join_table, "r", newline="", encoding="utf-8-sig") as f:
                reader = csv.DictReader(f)

                with arcpy.da.InsertCursor(
                    str(attribute_table),
                    [join_field, value_field]
                ) as cursor:

                    for row in reader:
                        key = str(row[join_field]).strip()

                        if not key:
                            raise ValueError("Join IDs cannot be blank.")

                        if key in seen_ids:
                            raise ValueError(
                                f"Duplicate join ID found: {key}"
                            )

                        seen_ids.add(key)

                        try:
                            numeric_value = float(row[value_field])
                        except (TypeError, ValueError):
                            raise ValueError(
                                f"Non-numeric value in {value_field} for ID {key}"
                            )

                        cursor.insertRow([key, numeric_value])

            arcpy.management.JoinField(
                str(output_fc),
                join_field,
                str(attribute_table),
                join_field,
                [value_field]
            )

            print(f"  Attribute table: {attribute_table.name}")
            print(f"  Joined field: {value_field}")

        return str(output_fc)

    except Exception as e:
        print(f"prepare_data error: {e}")
        raise


# Problem 2 (40 points)
def estimatePopulationInZone(source_polygons, population_field, study_zone,
                             output_fc):
    """Estimate population inside a study zone using areal interpolation."""
    temp_source = r"memory\pop_source"
    temp_zone = r"memory\combined_zone"

    try:
        # Validate inputs.
        if not arcpy.Exists(source_polygons):
            raise FileNotFoundError(
                f"Source polygons not found: {source_polygons}"
            )

        if not arcpy.Exists(study_zone):
            raise FileNotFoundError(
                f"Study zone not found: {study_zone}"
            )

        src_desc = arcpy.Describe(source_polygons)
        zone_desc = arcpy.Describe(study_zone)

        if src_desc.shapeType != "Polygon":
            raise ValueError("source_polygons must contain polygons.")

        if zone_desc.shapeType != "Polygon":
            raise ValueError("study_zone must contain polygons.")

        # Inputs must already share a projected CRS in meters.
        src_sr = src_desc.spatialReference
        zone_sr = zone_desc.spatialReference

        for sr, label in [(src_sr, "source polygons"),
                          (zone_sr, "study zone")]:
            if sr is None or sr.name == "Unknown":
                raise ValueError(
                    f"{label} has an unknown coordinate system."
                )

            if sr.type != "Projected":
                raise ValueError(
                    f"{label} must use a projected coordinate system."
                )

            if sr.linearUnitName.lower() not in ("meter", "metre"):
                raise ValueError(
                    f"{label} coordinate system must use meters."
                )

        if src_sr.name != zone_sr.name:
            raise ValueError(
                "source_polygons and study_zone must use the same CRS."
            )

        # Validate population field.
        fields = {f.name: f for f in arcpy.ListFields(source_polygons)}

        if population_field not in fields:
            raise ValueError(
                f"Population field '{population_field}' not found."
            )

        if fields[population_field].type not in (
            "SmallInteger", "Integer", "Single", "Double", "BigInteger"
        ):
            raise ValueError("Population field must be numeric.")

        with arcpy.da.SearchCursor(
            source_polygons,
            [population_field]
        ) as rows:
            for (population,) in rows:
                if population is None or population < 0:
                    raise ValueError(
                        "Population values must be nonnegative."
                    )

        # Validate output.
        output_fc = Path(output_fc)
        output_gdb = output_fc.parent

        if not arcpy.Exists(str(output_gdb)):
            raise FileNotFoundError(
                f"Output geodatabase does not exist: {output_gdb}"
            )

        if arcpy.Exists(str(output_fc)):
            raise FileExistsError(
                f"Output already exists: {output_fc}"
            )

        for temp in (temp_source, temp_zone):
            if arcpy.Exists(temp):
                arcpy.management.Delete(temp)

        # Copy source polygons so the input remains unchanged.
        arcpy.management.CopyFeatures(
            source_polygons,
            temp_source
        )

        arcpy.management.AddField(
            temp_source,
            "SRC_KM2",
            "DOUBLE"
        )

        arcpy.management.CalculateGeometryAttributes(
            temp_source,
            [["SRC_KM2", "AREA"]],
            area_unit="SQUARE_KILOMETERS"
        )

        # Dissolve the study zone so overlapping zone areas count once.
        arcpy.management.Dissolve(
            study_zone,
            temp_zone
        )

        # Intersect source polygons with the combined study zone.
        arcpy.analysis.Intersect(
            [temp_source, temp_zone],
            str(output_fc),
            join_attributes="ALL"
        )

        count = int(arcpy.management.GetCount(str(output_fc))[0])

        # Required empty-output case.
        if count == 0:
            arcpy.management.AddField(
                str(output_fc),
                "PART_KM2",
                "DOUBLE"
            )

            arcpy.management.AddField(
                str(output_fc),
                "EST_POP",
                "DOUBLE"
            )

            print(f"Output: {output_fc}")
            print("Estimated population in zone: 0.000000")
            return 0.0

        arcpy.management.AddField(
            str(output_fc),
            "PART_KM2",
            "DOUBLE"
        )

        arcpy.management.AddField(
            str(output_fc),
            "EST_POP",
            "DOUBLE"
        )

        arcpy.management.CalculateGeometryAttributes(
            str(output_fc),
            [["PART_KM2", "AREA"]],
            area_unit="SQUARE_KILOMETERS"
        )

        # Calculate area-weighted population.
        total_population = 0.0

        with arcpy.da.UpdateCursor(
            str(output_fc),
            [population_field, "SRC_KM2", "PART_KM2", "EST_POP"]
        ) as rows:

            for row in rows:
                population = row[0]
                full_area = row[1]
                part_area = row[2]

                if full_area is None or full_area <= 0:
                    raise ValueError(
                        "Source polygon area must be greater than zero."
                    )

                fraction = part_area / full_area

                if fraction < -1e-6 or fraction > 1 + 1e-6:
                    raise ValueError(
                        "Unexpected overlap fraction; inspect geometry."
                    )

                estimate = population * fraction
                row[3] = estimate
                rows.updateRow(row)

                total_population += estimate

        print(f"Output: {output_fc}")
        print(
            f"Estimated population in zone: "
            f"{total_population:.6f}"
        )

        return total_population

    except Exception as e:
        print(f"estimatePopulationInZone error: {e}")
        raise

    finally:
        for temp in (temp_source, temp_zone):
            if arcpy.Exists(temp):
                arcpy.management.Delete(temp)


# Problem 3 (40 points)
def summarizeLineLength(lines, polygons, polygon_id_field, output_fc):
    """Compute total line length within each polygon in kilometers."""
    temp_intersect = r"memory\line_polygon_intersect"
    temp_stats = r"memory\line_length_stats"

    try:
        # Validate inputs.
        if not arcpy.Exists(lines):
            raise FileNotFoundError(f"Lines not found: {lines}")

        if not arcpy.Exists(polygons):
            raise FileNotFoundError(f"Polygons not found: {polygons}")

        line_desc = arcpy.Describe(lines)
        poly_desc = arcpy.Describe(polygons)

        if line_desc.shapeType != "Polyline":
            raise ValueError("lines must be a polyline feature class.")

        if poly_desc.shapeType != "Polygon":
            raise ValueError("polygons must be a polygon feature class.")

        # Inputs must already share a projected CRS in meters.
        line_sr = line_desc.spatialReference
        poly_sr = poly_desc.spatialReference

        for sr, label in [(line_sr, "lines"), (poly_sr, "polygons")]:
            if sr is None or sr.name == "Unknown":
                raise ValueError(
                    f"{label} has an unknown coordinate system."
                )

            if sr.type != "Projected":
                raise ValueError(
                    f"{label} must use a projected coordinate system."
                )

            if sr.linearUnitName.lower() not in ("meter", "metre"):
                raise ValueError(
                    f"{label} coordinate system must use meters."
                )

        if line_sr.name != poly_sr.name:
            raise ValueError(
                "Lines and polygons must use the same projected CRS."
            )

        # Validate polygon ID field.
        fields = {f.name: f for f in arcpy.ListFields(polygons)}

        if polygon_id_field not in fields:
            raise ValueError(
                f"Polygon ID field '{polygon_id_field}' not found."
            )

        if fields[polygon_id_field].type not in (
            "String", "SmallInteger", "Integer", "BigInteger"
        ):
            raise ValueError(
                "Polygon ID must be a text or integer field."
            )

        seen_ids = set()

        with arcpy.da.SearchCursor(
            polygons,
            [polygon_id_field]
        ) as cursor:

            for (polygon_id,) in cursor:
                if polygon_id is None:
                    raise ValueError(
                        "Polygon IDs cannot be null."
                    )

                if polygon_id in seen_ids:
                    raise ValueError(
                        f"Duplicate polygon ID found: {polygon_id}"
                    )

                seen_ids.add(polygon_id)

        # Validate output.
        output_fc = Path(output_fc)
        output_gdb = output_fc.parent

        if not arcpy.Exists(str(output_gdb)):
            raise FileNotFoundError(
                f"Output geodatabase does not exist: {output_gdb}"
            )

        if arcpy.Exists(str(output_fc)):
            raise FileExistsError(
                f"Output already exists: {output_fc}"
            )

        for temp in (temp_intersect, temp_stats):
            if arcpy.Exists(temp):
                arcpy.management.Delete(temp)

        # Copy all polygons to the final output.
        arcpy.management.CopyFeatures(
            polygons,
            str(output_fc)
        )

        arcpy.management.AddField(
            str(output_fc),
            "LINE_KM",
            "DOUBLE"
        )

        arcpy.management.CalculateField(
            str(output_fc),
            "LINE_KM",
            "0",
            "PYTHON3"
        )

        # Intersect lines with polygons. LINE output ensures point-only
        # touches add no length.
        arcpy.analysis.Intersect(
            [lines, polygons],
            temp_intersect,
            join_attributes="ALL",
            output_type="LINE"
        )

        count = int(arcpy.management.GetCount(temp_intersect)[0])

        if count == 0:
            print(f"Output: {output_fc}")
            print("No line segments intersect the polygons.")
            return str(output_fc)

        # Calculate intersected segment length in kilometers.
        arcpy.management.AddField(
            temp_intersect,
            "SEG_KM",
            "DOUBLE"
        )

        arcpy.management.CalculateField(
            temp_intersect,
            "SEG_KM",
            "!shape.length@KILOMETERS!",
            "PYTHON3"
        )

        # Summarize by polygon ID.
        arcpy.analysis.Statistics(
            temp_intersect,
            temp_stats,
            [["SEG_KM", "SUM"]],
            polygon_id_field
        )

        # Join totals back to all polygons.
        arcpy.management.JoinField(
            str(output_fc),
            polygon_id_field,
            temp_stats,
            polygon_id_field,
            ["SUM_SEG_KM"]
        )

        arcpy.management.CalculateField(
            str(output_fc),
            "LINE_KM",
            "0 if !SUM_SEG_KM! == None else !SUM_SEG_KM!",
            "PYTHON3"
        )

        arcpy.management.DeleteField(
            str(output_fc),
            ["SUM_SEG_KM"]
        )

        print(f"Output: {output_fc}")
        print("Line-length summary completed.")

        return str(output_fc)

    except Exception as e:
        print(f"summarizeLineLength error: {e}")
        raise

    finally:
        for temp in (temp_intersect, temp_stats):
            if arcpy.Exists(temp):
                arcpy.management.Delete(temp)


######################################################################
# MAKE NO CHANGES BEYOND THIS POINT.
######################################################################
if __name__ == "__main__" and hawkid()[1] == "hawkid":
    print("### Error: YOU MUST provide your HawkID in the hawkid() function.")
