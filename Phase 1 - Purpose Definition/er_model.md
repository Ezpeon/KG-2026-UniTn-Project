```mermaid
classDiagram
    direction TB

    class HealthFacility {
        string code
        string name
        string address
        string phone
        float latitude
        float longitude
        boolean withinWalkingRange
    }
    class Hospital {
        string hospitalType
    }
    class HealthStructure {
        List~string~ careType
    }
    class MedicineShop
    class Pharmacy
    class Parapharmacy
    class BloodSamplingPoint
    class Stop {
        string code
        string name
        float latitude
        float longitude
        boolean wheelchairAccessible
    }
    class Line {
        string code
        string name
        string mode
        boolean wheelchairAccessible
    }
    class Municipality {
        string istatCode
        string name
        float latitude
        float longitude
        string wikidataId
    }

    HealthFacility <|-- Hospital
    HealthFacility <|-- HealthStructure
    HealthFacility <|-- MedicineShop
    HealthFacility <|-- BloodSamplingPoint
    MedicineShop <|-- Pharmacy
    MedicineShop <|-- Parapharmacy

    HealthFacility "0..*" --> "1" Municipality : locatedIn
    Stop "0..*" --> "1" Municipality : locatedIn
    HealthFacility "0..*" --> "1..*" Stop : nearStop
    Stop "1..*" --> "1..*" Line : servedBy
    Stop "0..*" --> "0..*" Stop : changeTo
```
