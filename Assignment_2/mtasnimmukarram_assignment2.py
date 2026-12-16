import os
import arcpy

###################################################################### 
# Edit the following function definition, replacing the words
# 'name' with your name and 'hawkid' with your hawkid.
# 
# Note: Your hawkid is the login name you use to access ICON, and not
# your firsname-lastname@uiowa.edu email address.
# 
# def hawkid():
#     return(["Caglar Koylu", "ckoylu"])
###################################################################### 
def hawkid():
    return(["Mirza Md Tasnim Mukarram", "mtasnimmukarram"])

###################################################################### 
# Problem 1 (10 Points)
#
# This function reads all the feature classes in a workspace (folder or geodatabase) and
# prints the name of each feature class and the geometry type of that feature class in the following format:
# 'states is a point feature class'

###################################################################### 
def printFeatureClassNames(workspace):
    try:
        # 1. Check that the workspace exists and really is a workspace
        if not arcpy.Exists(workspace):
            raise ValueError(f"Workspace '{workspace}' does not exist.")
        if arcpy.Describe(workspace).dataType not in ("Workspace", "Folder"):
            raise ValueError(f"'{workspace}' is not a folder or geodatabase.")

        # 2. Point ArcPy at the workspace and list its feature classes
        arcpy.env.workspace = workspace
        featureClasses = arcpy.ListFeatureClasses()

        if not featureClasses:  # None or empty list
            print(f"No feature classes found in '{workspace}'.")
            return

        # 3. Describe each feature class and print its geometry type
        for fc in featureClasses:
            shapeType = arcpy.Describe(fc).shapeType  # Point, Polyline, Polygon...
            print(f"{fc} is a {shapeType.lower()} feature class")

    except ValueError as e:
        print(f"Input error in printFeatureClassNames: {e}")
    except arcpy.ExecuteError:
        print("ArcPy error in printFeatureClassNames:\n" + arcpy.GetMessages(2))
    except Exception as e:
        print(f"Unexpected error in printFeatureClassNames: {e}")

###################################################################### 
# Problem 2 (20 Points)
#
# This function reads all the attribute names in a feature class or shape file and
# prints the name of each attribute name and its type (e.g., integer, float, double)
# only if it is a numerical type

###################################################################### 
def printNumericalFieldNames(inputFc, workspace):
    # Field.type values that hold numbers (OID is left out on purpose)
    numericTypes = ("SmallInteger", "Integer", "BigInteger", "Single", "Double")
    try:
        # 1. Validate the workspace, then the input dataset inside it
        if not arcpy.Exists(workspace):
            raise ValueError(f"Workspace '{workspace}' does not exist.")
        arcpy.env.workspace = workspace

        if not arcpy.Exists(inputFc):
            raise ValueError(f"'{inputFc}' was not found in '{workspace}'.")
        if arcpy.Describe(inputFc).dataType not in ("FeatureClass", "ShapeFile"):
            raise ValueError(f"'{inputFc}' is not a feature class or shapefile.")

        # 2. Loop through the fields and print only the numerical ones
        foundNumeric = False
        for field in arcpy.ListFields(inputFc):
            if field.type in numericTypes:
                print(f"{field.name}: {field.type}")
                foundNumeric = True

        if not foundNumeric:
            print(f"'{inputFc}' has no numerical fields.")

    except ValueError as e:
        print(f"Input error in printNumericalFieldNames: {e}")
    except arcpy.ExecuteError:
        print("ArcPy error in printNumericalFieldNames:\n" + arcpy.GetMessages(2))
    except Exception as e:
        print(f"Unexpected error in printNumericalFieldNames: {e}")

###################################################################### 
# Problem 3 (30 Points)
#
# Given a geodatabase with feature classes, and shape type (point, line or polygon) and an output geodatabase:
# this function creates a new geodatabase and copying only the feature classes with the given shape type into the new geodatabase

###################################################################### 
def exportFeatureClassesByShapeType(input_geodatabase, shapeType, output_geodatabase):
    # Map the user's word to the value Describe().shapeType returns
    shapeLookup = {"point": "Point", "line": "Polyline",
                   "polyline": "Polyline", "polygon": "Polygon"}
    try:
        # 1. Validate the input geodatabase
        if not arcpy.Exists(input_geodatabase):
            raise ValueError(f"Input geodatabase '{input_geodatabase}' does not exist.")
        if arcpy.Describe(input_geodatabase).dataType != "Workspace":
            raise ValueError(f"'{input_geodatabase}' is not a geodatabase.")

        # 2. Validate the requested shape type
        shapeKey = str(shapeType).strip().lower()
        if shapeKey not in shapeLookup:
            raise ValueError(f"Shape type '{shapeType}' is invalid; use point, line, or polygon.")
        targetShape = shapeLookup[shapeKey]

        # 3. Work out the output folder and .gdb name
        outFolder, outName = os.path.split(output_geodatabase)
        if not outName.lower().endswith(".gdb"):
            outName += ".gdb"
        if outFolder == "":  # only a name given: put it next to the input gdb
            outFolder = os.path.dirname(os.path.abspath(input_geodatabase))
        if not os.path.isdir(outFolder):
            raise ValueError(f"Output folder '{outFolder}' does not exist.")
        output_geodatabase = os.path.join(outFolder, outName)

        if os.path.abspath(output_geodatabase) == os.path.abspath(input_geodatabase):
            raise ValueError("Output geodatabase must be different from the input geodatabase.")

        # 4. Create the output geodatabase (reuse it if it already exists)
        if arcpy.Exists(output_geodatabase):
            print(f"'{output_geodatabase}' already exists; using the existing geodatabase.")
        else:
            arcpy.management.CreateFileGDB(outFolder, outName)
            print(f"Created '{output_geodatabase}'.")

        # 5. Copy only the feature classes with the matching geometry
        arcpy.env.workspace = input_geodatabase
        copiedCount = 0
        for fc in arcpy.ListFeatureClasses() or []:
            if arcpy.Describe(fc).shapeType != targetShape:
                continue
            outFc = os.path.join(output_geodatabase, fc)
            if arcpy.Exists(outFc):
                print(f"Skipped '{fc}': it already exists in the output geodatabase.")
                continue
            arcpy.management.CopyFeatures(os.path.join(input_geodatabase, fc), outFc)
            print(f"Copied '{fc}'.")
            copiedCount += 1

        print(f"{copiedCount} {shapeKey} feature class(es) copied to '{output_geodatabase}'.")

    except ValueError as e:
        print(f"Input error in exportFeatureClassesByShapeType: {e}")
    except arcpy.ExecuteError:
        print("ArcPy error in exportFeatureClassesByShapeType:\n" + arcpy.GetMessages(2))
    except Exception as e:
        print(f"Unexpected error in exportFeatureClassesByShapeType: {e}")

###################################################################### 
# Problem 4 (40 Points)
#
# Given an input feature class or a shape file and a table in a geodatabase or a folder workspace,
# join the table to the feature class using one-to-one and export to a new feature class.
# Print the results of the joined output to show how many records matched and unmatched in the join operation. 

###################################################################### 
def exportAttributeJoin(inputFc, idFieldInputFc, inputTable, idFieldTable, workspace):
    joinLayer = "hw2_join_layer"                      # temporary layer name
    oldQualified = arcpy.env.qualifiedFieldNames      # restored at the end
    try:
        # 1. Validate the workspace and both input datasets
        if not arcpy.Exists(workspace):
            raise ValueError(f"Workspace '{workspace}' does not exist.")
        arcpy.env.workspace = workspace

        if not arcpy.Exists(inputFc):
            raise ValueError(f"Feature class '{inputFc}' was not found in '{workspace}'.")
        if not arcpy.Exists(inputTable):
            raise ValueError(f"Table '{inputTable}' was not found in '{workspace}'.")

        # 2. Make sure both ID fields exist and warn on a type mismatch
        fcFields = {f.name.lower(): f.type for f in arcpy.ListFields(inputFc)}
        tableFields = {f.name.lower(): f.type for f in arcpy.ListFields(inputTable)}
        if idFieldInputFc.lower() not in fcFields:
            raise ValueError(f"Field '{idFieldInputFc}' is not in '{inputFc}'.")
        if idFieldTable.lower() not in tableFields:
            raise ValueError(f"Field '{idFieldTable}' is not in '{inputTable}'.")
        fcIsText = fcFields[idFieldInputFc.lower()] == "String"
        tableIsText = tableFields[idFieldTable.lower()] == "String"
        if fcIsText != tableIsText:
            print("Warning: one ID field is text and the other is numeric; the join may fail.")

        # 3. Build an output name and avoid overwriting existing data
        fcBase = os.path.splitext(os.path.basename(inputFc))[0]
        tableBase = os.path.splitext(os.path.basename(inputTable))[0]
        outName = arcpy.ValidateTableName(f"{fcBase}_{tableBase}_join", workspace)
        if arcpy.Describe(workspace).dataType == "Folder":
            outName += ".shp"                         # folder workspace -> shapefile
        outFc = os.path.join(workspace, outName)
        if arcpy.Exists(outFc):
            outFc = arcpy.CreateUniqueName(outName, workspace)
            print(f"Output already exists; writing to '{outFc}' instead.")

        # 4. Make a feature layer and add a one-to-one join (keep all features)
        if arcpy.Exists(joinLayer):
            arcpy.management.Delete(joinLayer)
        arcpy.management.MakeFeatureLayer(inputFc, joinLayer)
        arcpy.management.AddJoin(joinLayer, idFieldInputFc, inputTable, idFieldTable,
                                 "KEEP_ALL", join_operation="JOIN_ONE_TO_FIRST")

        # 5. Count matches: the join-table ID is null where nothing matched.
        #    Joined fields are qualified (table.field); join-table fields come
        #    after the input fields, so the last name match is the table's ID.
        joinedNames = [f.name for f in arcpy.ListFields(joinLayer)]
        tableIdField = [n for n in joinedNames
                        if n.split(".")[-1].lower() == idFieldTable.lower()][-1]

        matched, unmatched = 0, 0
        with arcpy.da.SearchCursor(joinLayer, [tableIdField]) as cursor:
            for (value,) in cursor:
                if value is None:
                    unmatched += 1
                else:
                    matched += 1
        print(f"Records matched: {matched}")
        print(f"Records not matched: {unmatched}")

        # 6. Export the joined layer to a new feature class
        arcpy.env.qualifiedFieldNames = False         # cleaner output field names
        arcpy.management.CopyFeatures(joinLayer, outFc)
        print(f"Joined feature class exported to '{outFc}'.")

    except ValueError as e:
        print(f"Input error in exportAttributeJoin: {e}")
    except arcpy.ExecuteError:
        print("ArcPy error in exportAttributeJoin:\n" + arcpy.GetMessages(2))
    except Exception as e:
        print(f"Unexpected error in exportAttributeJoin: {e}")
    finally:
        # Always restore the environment and remove the temporary layer
        arcpy.env.qualifiedFieldNames = oldQualified
        try:
            if arcpy.Exists(joinLayer):
                arcpy.management.Delete(joinLayer)
        except Exception:
            pass


######################################################################
# MAKE NO CHANGES BEYOND THIS POINT.
######################################################################
if __name__ == '__main__' and hawkid()[1] == "hawkid":
    print('### Error: YOU MUST provide your hawkid in the hawkid() function.')
