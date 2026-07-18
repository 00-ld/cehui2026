package com.at;

import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;
import org.springframework.boot.web.servlet.ServletComponentScan;
import org.springframework.scheduling.annotation.EnableScheduling;



@ServletComponentScan
@SpringBootApplication
@EnableScheduling
public class ChemicalApplication {

    public static void main(String[] args) {
        SpringApplication.run(ChemicalApplication.class, args);
    }

}
