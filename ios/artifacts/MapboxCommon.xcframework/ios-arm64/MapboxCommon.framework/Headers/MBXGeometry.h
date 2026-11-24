#ifndef MBXGeometry_h
#define MBXGeometry_h

#import <Foundation/Foundation.h>

// NOLINTNEXTLINE(modernize-use-using)
typedef enum {
    MBXGeometryType_Empty NS_SWIFT_NAME(GeometryType_Empty),
    MBXGeometryType_Point NS_SWIFT_NAME(GeometryType_Point),
    MBXGeometryType_Line NS_SWIFT_NAME(GeometryType_Line),
    MBXGeometryType_Polygon NS_SWIFT_NAME(GeometryType_Polygon),
    MBXGeometryType_MultiPoint NS_SWIFT_NAME(GeometryType_MultiPoint),
    MBXGeometryType_MultiLine NS_SWIFT_NAME(GeometryType_MultiLine),
    MBXGeometryType_MultiPolygon NS_SWIFT_NAME(GeometryType_MultiPolygon),
    MBXGeometryType_GeometryCollection NS_SWIFT_NAME(GeometryType_GeometryCollection)
} MBXGeometryType NS_SWIFT_NAME(GeometryType);

NS_SWIFT_NAME(Geometry)
__attribute__((visibility("default")))
@interface MBXGeometry : NSObject<NSCopying>

@property(readonly) MBXGeometryType geometryType;
@property(readonly, nonnull) void *geometry;

- (nonnull instancetype)initWithPoint:(nonnull NSValue *)point;
- (nonnull instancetype)initWithLine:(nonnull NSArray<NSValue *> *)points;
- (nonnull instancetype)initWithPolygon:(nonnull NSArray<NSArray<NSValue *> *> *)rings;
- (nonnull instancetype)initWithMultiPoint:(nonnull NSArray<NSValue *> *)points;
- (nonnull instancetype)initWithMultiLine:(nonnull NSArray<NSArray<NSValue *> *> *)lines;
- (nonnull instancetype)initWithMultiPolygon:(nonnull NSArray<NSArray<NSArray<NSValue *> *> *> *)polygons;
- (nonnull instancetype)initWithGeometryCollection:(nonnull NSArray<MBXGeometry *> *)members;

- (BOOL)isEqualToGeometry:(nonnull MBXGeometry *)other;

- (NSValue *_Nullable)extractLocations;
- (NSArray<NSValue *> *_Nullable)extractLocationsArray;
- (NSArray<NSArray<NSValue *> *> *_Nullable)extractLocations2DArray;
- (NSArray<NSArray<NSArray<NSValue *> *> *> *_Nullable)extractLocations3DArray;
- (NSArray<MBXGeometry *> *_Nullable)extractGeometriesArray;

@end

#endif /* MBXGeometry_h */
