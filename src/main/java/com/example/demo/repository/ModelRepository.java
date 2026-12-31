package com.example.demo.repository;

import com.example.demo.entity.MlModel;
import java.util.UUID;
import org.springframework.data.jpa.repository.*;

public interface ModelRepository extends JpaRepository<MlModel, UUID>, JpaSpecificationExecutor<MlModel> {
    boolean existsByOwnerId(UUID id);
}
