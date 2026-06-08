# Host: localhost  (Version: 5.7.26)
# Date: 2022-11-01 10:29:20
# Generator: MySQL-Front 5.3  (Build 4.234)

/*!40101 SET NAMES utf8 */;

#
# Structure for table "admin"
#

DROP TABLE IF EXISTS `admin`;
CREATE TABLE `admin` (
  `Id` int(11) NOT NULL AUTO_INCREMENT,
  `username` varchar(255) COLLATE utf8_unicode_ci DEFAULT NULL,
  `userpass` varchar(255) COLLATE utf8_unicode_ci DEFAULT NULL,
  PRIMARY KEY (`Id`)
) ENGINE=MyISAM AUTO_INCREMENT=2 DEFAULT CHARSET=utf8 COLLATE=utf8_unicode_ci;

#
# Data for table "admin"
#

/*!40000 ALTER TABLE `admin` DISABLE KEYS */;
INSERT INTO `admin` VALUES (1,'admin','97 100 109 105 110');
/*!40000 ALTER TABLE `admin` ENABLE KEYS */;

#
# Structure for table "filename"
#

DROP TABLE IF EXISTS `filename`;
CREATE TABLE `filename` (
  `Id` int(11) NOT NULL AUTO_INCREMENT,
  `path` varchar(255) COLLATE utf8_unicode_ci DEFAULT NULL,
  PRIMARY KEY (`Id`)
) ENGINE=MyISAM AUTO_INCREMENT=3 DEFAULT CHARSET=utf8 COLLATE=utf8_unicode_ci;

#
# Data for table "filename"
#

/*!40000 ALTER TABLE `filename` DISABLE KEYS */;
INSERT INTO `filename` VALUES (2,'arlogined.php');
/*!40000 ALTER TABLE `filename` ENABLE KEYS */;

#
# Structure for table "liuyanban"
#

DROP TABLE IF EXISTS `liuyanban`;
CREATE TABLE `liuyanban` (
  `Id` int(11) NOT NULL AUTO_INCREMENT,
  `display` int(11) DEFAULT '1',
  `nice` varchar(255) COLLATE utf8_unicode_ci DEFAULT NULL,
  `say` varchar(255) COLLATE utf8_unicode_ci DEFAULT NULL,
  PRIMARY KEY (`Id`)
) ENGINE=MyISAM AUTO_INCREMENT=2 DEFAULT CHARSET=utf8 COLLATE=utf8_unicode_ci;

#
# Data for table "liuyanban"
#

/*!40000 ALTER TABLE `liuyanban` DISABLE KEYS */;
INSERT INTO `liuyanban` VALUES (1,1,'danglina','你们好'),(2,1,'liujiannan','网络21级的同学们'),(3,1,'danglina','感谢大家上网络安全实训'),(4,1,'liujiannan','祝愿大家前程似锦，事事如意'),(5,1,'danglina','希望大家未来不悲伤、不犹豫、不彷徨');
INSERT INTO `liuyanban` VALUES (6,1,'zhangshiman','24001450228-张诗曼的留言');
/*!40000 ALTER TABLE `liuyanban` ENABLE KEYS */;
